"""Small, dependency-free validator for the documented Markdown subset (Python 3.10+)."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import posixpath
import re
import subprocess
import sys
import uuid
from pathlib import Path
from urllib.parse import unquote, urlsplit

from classifications import (REGISTRY, RegistryError, allocate, atomic_update,
                             load_registry, numeric_key, registry_hash, retire, rename,
                             validate_article_classification, validate_evolution, require_document_registry)
from provenance import REGISTRY as SOURCE_REGISTRY, validate_sources

PRIVATE_ROOTS = {"inbox", "memory", "projects", "research", "daily", "publish-candidates"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
PRIVATE_ASSET_EXTS = IMAGE_EXTS | {".pdf", ".txt"}
PUBLIC_SCAFFOLD = {
    ".gitignore", ".gitattributes", "README.md", "AGENTS.md", "CONTENT.md",
    "PUBLICATION.md", "VALIDATION.md", "TODO.md", "wiki.json",
    "scripts/wiki.py", "tests/test_wiki.py", "templates/article.md.template",
    ".github/pull_request_template.md", "assets/.gitkeep",
    REGISTRY, "scripts/classifications.py", "tests/test_classifications.py",
    SOURCE_REGISTRY, "scripts/provenance.py", "tests/test_provenance.py",
}
FIELDS = {"id", "title", "category", "classification", "tags", "status", "visibility",
          "created", "updated", "evidence"}
LINK = re.compile(r"(!?)\[([^\]\n]*)\]\(([^()\s]+)\)")
SECRETS = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    r"|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
    r"|AKIA[A-Z0-9]{16}|sk-[A-Za-z0-9_-]{32,}"
)

class Invalid(ValueError):
    pass

def git(repo: Path, *args: str) -> bytes:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if result.returncode:
        raise Invalid("git command failed: " + " ".join(args[:2]) + ": "
                      + result.stderr.decode("utf-8", errors="replace").strip())
    return result.stdout

def safe_path(path: str) -> bool:
    return (bool(path) and not path.startswith("/") and "\\" not in path
            and ":" not in path and not any(ord(c) < 32 for c in path)
            and all(part.casefold() not in {"", ".", "..", ".git"}
                    and not part.endswith((".", " "))
                    and not re.fullmatch(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?", part, re.I)
                    for part in path.split("/")))

def working_files(root: Path) -> dict[str, bytes]:
    names = git(root, "ls-files", "-co", "--exclude-standard", "-z").decode("utf-8").split("\0")
    files = {}
    for name in sorted(set(names) - {""}):
        path = root / name
        if not safe_path(name) or path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise Invalid("unsafe path or symlink: " + name)
        if not path.is_file():
            raise Invalid("missing file: " + name)
        if path.stat().st_size > 5 * 1024 * 1024:
            raise Invalid("file exceeds 5 MiB: " + name)
        files[name] = path.read_bytes()
    return files

def snapshot(repo: Path, commit: str) -> dict[str, bytes]:
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise Invalid("use a full lowercase 40-character commit SHA")
    if git(repo, "rev-parse", commit + "^{commit}").decode().strip() != commit:
        raise Invalid("not an exact commit")
    files = {}
    for entry in git(repo, "ls-tree", "-r", "-z", "--full-tree", commit).split(b"\0"):
        if not entry:
            continue
        meta, raw_name = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        name = raw_name.decode("utf-8")
        if mode not in {"100644", "100755"} or kind != "blob" or not safe_path(name):
            raise Invalid("unsupported tree entry: " + name)
        if int(git(repo, "cat-file", "-s", oid)) > 5 * 1024 * 1024:
            raise Invalid("file exceeds 5 MiB: " + name)
        files[name] = git(repo, "cat-file", "blob", oid)
    return files

def text(data: bytes) -> str:
    try:
        value = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise Invalid("text must be UTF-8") from exc
    if "\0" in value:
        raise Invalid("NUL in text")
    return value

def frontmatter(value: str) -> tuple[dict, str]:
    lines = value.splitlines()
    if not lines or lines[0] != "---":
        raise Invalid("missing frontmatter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise Invalid("unterminated frontmatter") from exc
    metadata = {}
    list_key = None
    for line in lines[1:end]:
        if not line.strip():
            continue
        if line.startswith("  - ") and list_key == "tags":
            metadata["tags"].append(line[4:].strip())
            continue
        match = re.fullmatch(r"([a-z]+):(?: (.*))?", line)
        if not match:
            raise Invalid("unsupported frontmatter syntax")
        key, raw = match.groups()
        if key not in FIELDS or key in metadata:
            raise Invalid("unknown or duplicate frontmatter key: " + key)
        raw = raw or ""
        list_key = None
        if key == "tags":
            if raw:
                try:
                    metadata[key] = json.loads(raw)
                except json.JSONDecodeError as exc:
                    raise Invalid("tags must be a JSON array or indented list") from exc
            else:
                metadata[key] = []
                list_key = key
        elif raw.startswith('"'):
            try:
                metadata[key] = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise Invalid("quoted scalars must use JSON double-quote syntax") from exc
        else:
            if not raw or raw[0] in "'&*!>|[{" or " #" in raw or ": " in raw:
                raise Invalid("use plain text or JSON double quotes for scalar values")
            metadata[key] = raw
    if set(metadata) != FIELDS:
        raise Invalid("missing fields: " + ", ".join(sorted(FIELDS - set(metadata))))
    for key in FIELDS - {"tags"}:
        if not isinstance(metadata[key], str) or not metadata[key].strip():
            raise Invalid(key + " must be a nonempty string")
    try:
        if str(uuid.UUID(metadata["id"])) != metadata["id"]:
            raise ValueError()
    except ValueError as exc:
        raise Invalid("id must be a canonical lowercase UUID") from exc
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", metadata["category"]):
        raise Invalid("category must be an ASCII slug")
    if len(numeric_key(metadata["classification"])) != 3:
        raise Invalid("classification must be a three-level code such as 1-2-12")
    tags = metadata["tags"]
    if (not isinstance(tags, list) or any(not isinstance(t, str) or
        not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", t) for t in tags)
        or len(tags) != len(set(tags))):
        raise Invalid("tags must be unique ASCII slugs")
    if metadata["status"] not in {"draft", "review", "approved", "archived"}:
        raise Invalid("invalid status")
    if metadata["visibility"] not in {"private", "public"}:
        raise Invalid("invalid visibility")
    if metadata["evidence"] not in {"confirmed", "user-decision", "hypothesis", "unverified", "mixed"}:
        raise Invalid("invalid evidence")
    try:
        for key in ("created", "updated"):
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", metadata[key]):
                raise ValueError()
            dt.date.fromisoformat(metadata[key])
        if metadata["created"] > metadata["updated"]:
            raise ValueError()
    except ValueError as exc:
        raise Invalid("dates must be YYYY-MM-DD with created <= updated") from exc
    return metadata, "\n".join(lines[end + 1:])

def prose_mask(body: str) -> str:
    """Mask code without changing offsets; shared by validation and relocation."""
    output = list(body)
    def mask(start, end):
        for position in range(start, end):
            if output[position] not in "\r\n":
                output[position] = " "
    def inline(start, end):
        runs = list(re.finditer(r"(?<!`)(`+)(?!`)", body[start:end]))
        next_run, seen = {}, {}
        for index in range(len(runs) - 1, -1, -1):
            length = len(runs[index][0])
            if length in seen:
                next_run[index] = seen[length]
            seen[length] = index
        index = 0
        while index < len(runs):
            if index in next_run:
                closing = next_run[index]
                mask(start + runs[index].start(), start + runs[closing].end())
                index = closing + 1
            else:
                index += 1
    fence, offset, paragraph = None, 0, 0
    for line in body.splitlines(keepends=True):
        plain = line.rstrip("\r\n")
        if fence is not None:
            mask(offset, offset + len(line))
            if re.fullmatch(r" {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}[ \t]*", plain):
                fence = None
            paragraph = offset + len(line)
        else:
            marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", plain)
            if marker and (marker[1][0] != "`" or "`" not in marker[2]):
                inline(paragraph, offset)
                fence = marker[1]
                mask(offset, offset + len(line))
                paragraph = offset + len(line)
            elif not plain.strip():
                inline(paragraph, offset)
                paragraph = offset + len(line)
        offset += len(line)
    if fence is not None:
        raise Invalid("unclosed code fence")
    inline(paragraph, len(body))
    return "".join(output)


def prose(body: str) -> str:
    return prose_mask(body)

def links(body: str) -> list[tuple[bool, str]]:
    visible = prose(body)
    if (re.search(r"<\s*/?[A-Za-z][^>]*>", visible)
        or re.search(r"^\s*\[[^\]]+\]:", visible, re.M)
        or re.search(r"\[[^\]]*\]\s*\[[^\]]*\]", visible) or "[[" in visible):
        raise Invalid("HTML, reference links and wikilinks are outside the supported subset")
    matches = list(LINK.finditer(visible))
    residue = LINK.sub("", visible)
    if "](" in residue or "] (" in residue or "![" in residue:
        raise Invalid("unsupported link syntax; use [text](relative/path.md)")
    return [(bool(m[1]), m[3]) for m in matches]

def target_path(source: str, url: str, image: bool) -> tuple[str | None, str]:
    parsed = urlsplit(url)
    if parsed.scheme:
        if parsed.scheme not in {"http", "https", "mailto"} or image:
            raise Invalid("unsafe scheme or remote image: " + url)
        return None, ""
    if parsed.netloc or parsed.query or "\\" in url or url.startswith("/"):
        raise Invalid("use repository-relative links without query strings")
    decoded = unquote(parsed.path)
    if "%" in decoded or ":" in decoded or "\\" in decoded or decoded.startswith("/"):
        raise Invalid("ambiguous or absolute local path")
    target = posixpath.normpath(posixpath.join(posixpath.dirname(source), decoded)) if decoded else source
    if not safe_path(target):
        raise Invalid("link escapes repository")
    return target, unquote(parsed.fragment)

def anchors(body: str) -> set[str]:
    found, counts = set(), {}
    for line in prose(body).splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)(?:\s+#+)?$", line)
        if match:
            slug = re.sub(r"[^\w\- ]", "", match[1].lower(), flags=re.UNICODE).replace(" ", "-")
            n = counts.get(slug, 0)
            counts[slug] = n + 1
            found.add(slug + (f"-{n}" if n else ""))
    return found

def image_ok(path: str, data: bytes) -> bool:
    ext = Path(path).suffix.lower()
    return ((ext == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n"))
            or (ext in {".jpg", ".jpeg"} and data.startswith(b"\xff\xd8\xff"))
            or (ext == ".webp" and data.startswith(b"RIFF") and data[8:12] == b"WEBP"))

def article_path(path: str, role: str) -> bool:
    return path.endswith(".md") and path.split("/")[0] in (PRIVATE_ROOTS if role == "private" else {"docs"})

def validate(files: dict[str, bytes], role: str) -> list[str]:
    errors, ids, folded, bodies, articles = [], {}, {}, {}, {}
    if role not in {"private", "public"}:
        return ["wiki.json: role must be private or public"]
    try:
        registry = load_registry(files[REGISTRY])
        require_document_registry(registry)
    except (KeyError, RegistryError) as exc:
        return [REGISTRY + ": " + str(exc)]
    for name, data in sorted(files.items()):
        try:
            if not safe_path(name):
                raise Invalid("noncanonical path")
            if name.casefold() in folded:
                raise Invalid("case-insensitive path collision with " + folded[name.casefold()])
            folded[name.casefold()] = name
            first = name.split("/")[0]
            if role == "public" and name not in PUBLIC_SCAFFOLD:
                if not ((first == "docs" and name.endswith(".md"))
                        or (first == "assets" and Path(name).suffix.lower() in IMAGE_EXTS)):
                    raise Invalid("file is outside the public allowlist")
            if first in (PRIVATE_ROOTS if role == "private" else {"docs"}):
                if not name.endswith(".md") and not name.endswith("/.gitkeep"):
                    raise Invalid("article roots contain only .md files")
            if first == "assets" and not name.endswith("/.gitkeep"):
                allowed = PRIVATE_ASSET_EXTS if role == "private" else IMAGE_EXTS
                if Path(name).suffix.lower() not in allowed:
                    raise Invalid("unsupported attachment type")
                if Path(name).suffix.lower() in IMAGE_EXTS and not image_ok(name, data):
                    raise Invalid("image extension does not match signature")
            # Source archives are retained as evidence, not executable Wiki content.
            archived_reference = role == "private" and name.startswith("docs/reference/")
            if name.endswith((".md", ".md.template", ".json")) and not archived_reference:
                value = text(data)
                if SECRETS.search(value):
                    raise Invalid("possible credential found; inspect locally")
                if name.endswith(".md"):
                    body = value
                    if article_path(name, role):
                        meta, body = frontmatter(value)
                        validate_article_classification(meta, registry)
                        if meta["id"] in ids:
                            raise Invalid("duplicate article id with " + ids[meta["id"]])
                        ids[meta["id"]] = name
                        if role == "public" and (meta["visibility"] != "public" or meta["status"] != "approved"):
                            raise Invalid("public articles require visibility public and status approved")
                        articles[name] = meta
                    bodies[name] = body
        except (Invalid, ValueError) as exc:
            errors.append(f"{name}: {exc}")
    if SOURCE_REGISTRY in files:
        try:
            validate_sources(files[SOURCE_REGISTRY], articles)
        except ValueError as exc:
            errors.append(f"{SOURCE_REGISTRY}: {exc}")
    referenced_assets = set()
    for name, body in bodies.items():
        try:
            for is_image, url in links(body):
                target, fragment = target_path(name, url, is_image)
                if target is None:
                    continue
                if target not in files:
                    raise Invalid("missing link target: " + target)
                if is_image and (not target.startswith("assets/") or Path(target).suffix.lower() not in IMAGE_EXTS):
                    raise Invalid("images must be raster files under assets/")
                if target.startswith("assets/"):
                    referenced_assets.add(target)
                if role == "public" and article_path(name, role) and not target.startswith(("docs/", "assets/")):
                    raise Invalid("public article links outside docs/ and assets/")
                if fragment and target.endswith(".md"):
                    target_body = bodies.get(target)
                    if target_body is None or fragment not in anchors(target_body):
                        raise Invalid("missing or unsupported heading anchor: " + url)
        except (Invalid, ValueError) as exc:
            errors.append(f"{name}: {exc}")
    if role == "public":
        for name in files:
            if name.startswith("assets/") and not name.endswith("/.gitkeep") and name not in referenced_assets:
                errors.append(name + ": unreferenced public attachment")
    return errors

def check_registry_base(root: Path, data: bytes, base_ref: str | None = None) -> None:
    if base_ref is None:
        probe = subprocess.run(["git", "-C", str(root), "show-ref", "--verify", "--quiet",
                                "refs/remotes/origin/main"], capture_output=True)
        if probe.returncode == 1:
            return
        if probe.returncode != 0:
            raise Invalid("cannot inspect origin/main")
        base_ref = "refs/remotes/origin/main"
    if base_ref.startswith("-"):
        raise Invalid("invalid base ref")
    sha = git(root, "rev-parse", "--verify", base_ref + "^{commit}").decode().strip()
    exists = git(root, "ls-tree", "--name-only", sha, "--", REGISTRY).strip()
    current = load_registry(data)
    if not exists:
        return
    previous = load_registry(git(root, "show", sha + ":" + REGISTRY))
    validate_evolution(previous, current)
    if previous["schema_version"] < 3 and current["schema_version"] == 3:
        base_files = snapshot(root, sha)
        role = json.loads(text(base_files["wiki.json"]))["role"]
        def article_codes(files):
            result = {}
            for path, content in files.items():
                if article_path(path, role):
                    meta, _ = frontmatter(text(content))
                    if meta["id"] in result:
                        raise RegistryError("duplicate article UUID during numbering migration")
                    result[meta["id"]] = meta["classification"]
            return result
        mappings = current["migration"]["articles"]
        if article_codes(base_files) != {e["article_id"]: e["old_code"] for e in mappings}:
            raise RegistryError("numbering migration must cover every base article UUID and old code")
        actual = article_codes(working_files(root))
        if any(actual.get(e["article_id"]) != e["new_code"] for e in mappings):
            raise RegistryError("numbering migration must preserve every article UUID with its new code")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "new-id", "classify-list", "classify-add", "classify-retire", "classify-rename", "sources", "backlinks"])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--base-ref", help="registry history base; defaults to local origin/main when available")
    parser.add_argument("--parent", help="root, project code, or theme code")
    parser.add_argument("--name", help="project, theme, or document label")
    parser.add_argument("--code", help="classification code to retire or rename")
    parser.add_argument("--expect", help="SHA-256 returned by classify-list")
    parser.add_argument("--reason", help="reason for classification rename")
    parser.add_argument("--date", help="explicit rename date YYYY-MM-DD")
    parser.add_argument("--article-id", help="required UUID for document allocation; also filters sources")
    parser.add_argument("--path", help="repository-relative path for backlinks")
    args = parser.parse_args()
    if args.command == "new-id":
        print(uuid.uuid4())
        return 0
    try:
        files = working_files(args.root)
        config = json.loads(text(files["wiki.json"]))
        if config.get("schema_version") != 1 or set(config) != {"schema_version", "role"}:
            raise Invalid("unsupported wiki.json schema")
        if args.command == "classify-list":
            registry = load_registry(files[REGISTRY])
            registry["nodes"].sort(key=lambda node: numeric_key(node["code"]))
            print(json.dumps({"sha256": registry_hash(files[REGISTRY]), **registry}, ensure_ascii=False, indent=2))
            return 0
        if args.command in {"classify-add", "classify-retire", "classify-rename"}:
            if args.command == "classify-add":
                if args.parent is None or args.name is None:
                    raise Invalid("classify-add requires --parent and --name")
                parent = "" if args.parent == "root" else args.parent
                transform = lambda registry: allocate(registry, parent, args.name, args.article_id)
            elif args.command == "classify-retire":
                if args.code is None:
                    raise Invalid("classify-retire requires --code")
                transform = lambda registry: retire(registry, args.code)
            else:
                if any(value is None for value in (args.code, args.name, args.reason, args.date)):
                    raise Invalid("classify-rename requires --code, --name, --reason and --date")
                transform = lambda registry: rename(registry, args.code, args.name, args.reason, args.date)
            def review(data):
                proposed = working_files(args.root)
                proposed[REGISTRY] = data
                issues = validate(proposed, config["role"])
                if issues:
                    raise Invalid("\n".join(issues))
                check_registry_base(args.root, data, args.base_ref)
            result = atomic_update(args.root / REGISTRY, args.expect, transform, review)
            print(json.dumps(result, ensure_ascii=False))
            return 0
        errors = validate(files, config["role"])
        check_registry_base(args.root, files[REGISTRY], args.base_ref)
        if not errors and args.command == "sources":
            articles = {name: frontmatter(text(data))[0] for name, data in files.items()
                        if article_path(name, config["role"])}
            registry = (validate_sources(files[SOURCE_REGISTRY], articles)
                        if SOURCE_REGISTRY in files else {"articles": []})
            by_id = {entry["article_id"]: entry["sources"] for entry in registry["articles"]}
            if args.article_id and args.article_id not in {meta["id"] for meta in articles.values()}:
                raise Invalid("unknown article UUID")
            rows = [{"article_id": meta["id"], "path": name, "title": meta["title"],
                     "updated": meta["updated"], "sources": by_id.get(meta["id"], [])}
                    for name, meta in sorted(articles.items())
                    if not args.article_id or meta["id"] == args.article_id]
            print(json.dumps({"schema_version": 1, "articles": rows}, ensure_ascii=False, indent=2))
            return 0
        if not errors and args.command == "backlinks":
            if not args.path or not safe_path(args.path) or args.path not in files:
                raise Invalid("backlinks requires --path naming an existing repository file")
            refs = []
            for name, data in sorted(files.items()):
                if not name.endswith(".md") or (config["role"] == "private" and name.startswith("docs/reference/")):
                    continue
                body = frontmatter(text(data))[1] if article_path(name, config["role"]) else text(data)
                for image, url in links(body):
                    target, _ = target_path(name, url, image)
                    if target == args.path:
                        refs.append({"source_path": name, "url": url, "image": image})
            print(json.dumps({"path": args.path, "references": refs}, ensure_ascii=False, indent=2))
            return 0
    except (Invalid, KeyError, ValueError, OSError) as exc:
        print("FAIL: " + str(exc), file=sys.stderr)
        return 1
    if errors:
        print("\n".join("FAIL: " + e for e in errors), file=sys.stderr)
        return 1
    print(f"PASS: {config['role']} repository; {len(files)} files; "
          f"{sum(article_path(n, config['role']) for n in files)} articles")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
