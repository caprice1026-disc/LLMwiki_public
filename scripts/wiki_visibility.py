"""Display-only exclusions for private and public Wiki consumers."""
import re
from pathlib import Path

def compile_ignore(value: str) -> list:
    if len(value.encode("utf-8")) > 16384:
        raise ValueError(".wikiignore exceeds 16 KB")
    rules = []
    for line in value.splitlines():
        pattern = line.strip()
        if not pattern or pattern.startswith("#"):
            continue
        if len(rules) >= 256 or len(pattern) > 500:
            raise ValueError(".wikiignore has too many or too long rules")
        if any(c in pattern for c in "![]\\") or any(ord(c) < 32 for c in pattern):
            raise ValueError(".wikiignore supports paths, *, ** and ? only")
        pattern = pattern.removeprefix("/")
        directory = pattern.endswith("/")
        pattern = pattern.removesuffix("/")
        if not pattern or any(part in {"", ".", ".."} for part in pattern.split("/")):
            raise ValueError(".wikiignore requires repository-relative paths")
        result, i = "", 0
        while i < len(pattern):
            if pattern[i:i+3] == "**/":
                result += "(?:.*/)?"
                i += 3
            elif pattern[i:i+2] == "**":
                result += ".*"
                i += 2
            else:
                c = pattern[i]
                result += "[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c)
                i += 1
        rules.append(re.compile("^" + result + ("/.*" if directory else "") + "$"))
    return rules

def visible_files(files: dict[str, bytes]) -> list[str]:
    rules = compile_ignore(files.get(".wikiignore", b"").decode("utf-8"))
    return sorted(name for name in files
                  if not any(part.startswith(".") for part in name.split("/"))
                  and (name.lower().endswith(".md") or name.startswith("assets/"))
                  and not any(rule.fullmatch(name) for rule in rules))

def export_site(files: dict[str, bytes], output: Path) -> list[str]:
    names = visible_files(files)
    # Fresh output prevents hidden/removed files surviving from previous builds.
    if any(name.startswith("/") or "\\" in name or any(p in {"", ".", ".."} for p in name.split("/")) for name in names):
        raise ValueError("unsafe site path")
    output.mkdir(parents=True, exist_ok=False)
    for name in names:
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(files[name])
    return names
