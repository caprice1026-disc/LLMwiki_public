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

from classifications import (REGISTRY, RegistryError, allocate, atomic_update, empty_registry,
                             load_registry, numeric_key, registry_hash, retire,
                             validate_article_classification, validate_evolution)

PRIVATE_ROOTS = {"inbox", "memory", "projects", "research", "daily", "publish-candidates"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
PRIVATE_ASSET_EXTS = IMAGE_EXTS | {".pdf", ".txt"}
PUBLIC_SCAFFOLD = {
    ".gitignore", ".gitattributes", "README.md", "AGENTS.md", "CONTENT.md",
    "PUBLICATION.md", "VALIDATION.md", "TODO.md", "wiki.json",
    "scripts/wiki.py", "tests/test_wiki.py", "templates/article.md.template",
    ".github/pull_request_template.md", "assets/.gitkeep",
    REGISTRY, "scripts/classifications.py", "tests/test_classifications.py",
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

def prose(body: str) -> str:
    # Fences and inline code are literals, not navigable links.
    output = []
    fence = None
    for line in body.splitlines():
        marker = re.match(r"^\s{0,3}(" + chr(96) + r"{3,}|~{3,})", line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            output.append(line)
    if fence is not None:
        raise Invalid("unclosed code fence")
    return re.sub("(" + chr(96) + r"+).*?\1", "", "\n".join(output))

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
    errors, ids, folded, bodies = [], {}, {}, {}
    if role not in {"private", "public"}:
        return ["wiki.json: role must be private or public"]
    try:
        registry = load_registry(files[REGISTRY])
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
                    bodies[name] = body
        except (Invalid, ValueError) as exc:
            errors.append(f"{name}: {exc}")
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
    previous = load_registry(git(root, "show", sha + ":" + REGISTRY)) if exists else empty_registry()
    validate_evolution(previous, load_registry(data))

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "new-id", "classify-list", "classify-add", "classify-retire"])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--base-ref", help="registry history base; defaults to local origin/main when available")
    parser.add_argument("--parent", help="root, major code, or middle code")
    parser.add_argument("--name", help="classification label")
    parser.add_argument("--code", help="classification code to retire")
    parser.add_argument("--expect", help="SHA-256 returned by classify-list")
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
        if args.command in {"classify-add", "classify-retire"}:
            if args.command == "classify-add":
                if args.parent is None or args.name is None:
                    raise Invalid("classify-add requires --parent and --name")
                parent = "" if args.parent == "root" else args.parent
                transform = lambda registry: allocate(registry, parent, args.name)
            else:
                if args.code is None:
                    raise Invalid("classify-retire requires --code")
                transform = lambda registry: retire(registry, args.code)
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
