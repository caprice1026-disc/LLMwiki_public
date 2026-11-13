"""Prepare validated Public-only input for Blume, without changing source articles."""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

from wiki import Invalid, LINK, article_path, frontmatter, prose_mask, target_path, text, validate, working_files
from wiki_visibility import export_site


def route_for(name: str) -> str:
    parts = name.removeprefix("docs/").removesuffix(".md").split("/")
    if parts[-1] == "index":
        parts.pop()
    return "/" + "/".join(parts)


def sidebar_for(pages: list[dict]) -> list:
    """One navigation entry per page, using a folder index as its group link.

    Blume's automatic sidebar lists an index under its linked folder again.
    Explicit groups avoid that duplication, and an index-only folder becomes
    a plain page so it remains reachable without an empty disclosure group.
    """
    tree = {"index": None, "pages": [], "folders": {}}
    for page in sorted(pages, key=lambda page: page["source"]):
        parts = page["source"].removeprefix("docs/").split("/")
        parent = tree
        for folder in parts[:-1]:
            parent = parent["folders"].setdefault(folder, {"index": None, "pages": [], "folders": {}})
        if parts[-1] == "index.md":
            parent["index"] = page
        else:
            parent["pages"].append(page)

    def children(folder):
        items = [page["route"] for page in folder["pages"]]
        for name, child in sorted(folder["folders"].items()):
            index = child["index"]
            nested = children(child)
            node = {"label": index["title"] if index else name}
            if index:
                node["root"] = index["route"]
            if nested:
                node["items"] = nested
            items.append(node)
        return items

    root = tree["index"]
    return ([root["route"]] if root else []) + children(tree)


def prepare(root: Path, output: Path) -> dict:
    files = working_files(root)
    if json.loads(text(files["wiki.json"])) != {"schema_version": 1, "role": "public"}:
        raise Invalid("only a Public Wiki can be built")
    errors = validate(files, "public")
    if errors:
        raise Invalid("\n".join(errors))
    names = set(export_site(files, output / "export"))
    articles = sorted(n for n in names if article_path(n, "public"))
    if "docs/index.md" not in articles:
        raise Invalid("docs/index.md must be visible")
    routes, pages, assets = {}, [], set()
    for name in articles:
        route = route_for(name)
        key = route.casefold()
        if key in routes:
            raise Invalid("colliding public routes: " + name + " and " + routes[key])
        routes[key] = name
        meta, body = frontmatter(text(files[name]))
        # Blume renders the frontmatter title as H1; source articles keep their H1.
        body = re.sub(r"\A\s*# [^\n]*(?:\n|$)", "", body, count=1)
        replacements = []
        for match in LINK.finditer(prose_mask(body)):
            image, label, url = match.groups()
            target, fragment = target_path(name, url, bool(image))
            if target is None:
                continue
            if target not in names:
                raise Invalid(f"{name}: link points to a .wikiignore exclusion: {target}")
            if target.startswith("assets/"):
                assets.add(target)
                href = "/" + quote(target, safe="/")
            elif target in articles:
                href = quote(route_for(target), safe="/")
            else:
                raise Invalid(f"{name}: link is outside visible articles/assets: {target}")
            if fragment:
                href += "#" + quote(fragment)
            # The mask has the same offsets as body; code examples remain untouched.
            start, end = match.span(3)
            replacements.append((start, end, href))
        for start, end, href in reversed(replacements):
            body = body[:start] + href + body[end:]
        # Pin routes explicitly: Blume's automatic numeric-prefix stripping must not
        # change the URLs implied by the repository's filenames.
        prepared = ("---\ntitle: " + json.dumps(meta["title"], ensure_ascii=False)
                    + "\nslug: " + json.dumps(route, ensure_ascii=False) + "\n---\n" + body)
        (output / "export" / name).write_text(prepared, encoding="utf-8")
        pages.append({"source": name, "route": route, "title": meta["title"], "id": meta["id"]})
    for name in assets:
        dest = output / "public" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(output / "export" / name, dest)
    manifest = {"pages": pages, "assets": sorted(assets)}
    # Build-only configuration, outside public/. Derive it from exactly the
    # same validated and filtered page set as HTML, search and LLM output.
    (output / "sidebar.json").write_text(json.dumps(sidebar_for(pages), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "site-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = prepare(args.root.resolve(), args.output.resolve())
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print("FAIL: " + str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
