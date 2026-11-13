"""Repair the known Blume 2.2.7 HTML shell issues without rewriting page content.

Only identified Blume start tags are replaced. HTMLParser keeps scripts, styles,
comments and escaped code examples out of the transformation. The upstream
client scripts and data attributes remain intact, including client navigation.
"""
import argparse
from dataclasses import dataclass
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit


# Keep aligned with Blume 2.2.7 src/components/layout/PageActions.astro.
CHAT_URLS = {
    "chatgpt": "https://chatgpt.com/?hints=search&prompt=",
    "claude": "https://claude.ai/new?q=",
    "cursor": "https://cursor.com/link/prompt?text=",
    "scira": "https://scira.ai/?q=",
    "t3": "https://t3.chat/new?q=",
    "v0": "https://v0.app?q=",
}
VOID_TAGS = frozenset("area base br col embed hr img input link meta param source track wbr".split())


@dataclass
class Element:
    tag: str
    attrs: dict
    start: int
    raw: str


class BlumeHTML(HTMLParser):
    def __init__(self, text, site):
        super().__init__(convert_charrefs=False)
        self.site = site
        # HTMLParser counts only LF as a line break (not U+2028 or bare CR).
        self.lines = [0] + [i + 1 for i, char in enumerate(text) if char == "\n"]
        self.stack = []
        self.replacements = {}

    def replace(self, element, attrs):
        fields = "".join(" " + name + ("" if value is None else '="' + escape(value, quote=True) + '"')
                         for name, value in attrs.items())
        closing = " />" if element.raw.rstrip().endswith("/>") else ">"
        self.replacements[element.start] = (len(element.raw), "<" + element.tag + fields + closing)

    def handle_starttag(self, tag, attrs):
        self.start(tag, attrs, False)

    def handle_startendtag(self, tag, attrs):
        self.start(tag, attrs, True)

    def start(self, tag, attrs, self_closing):
        line, column = self.getpos()
        element = Element(tag, dict(attrs), self.lines[line - 1] + column, self.get_starttag_text())
        values = element.attrs.copy()
        if tag == "input" and "data-blume-search-input" in values and values.get("type") == "search" and values.get("role") == "combobox":
            # WAI's editable combobox pattern uses input[type=text]. Blume's
            # JavaScript selects data-blume-search-input, not the input type.
            values["type"] = "text"
            values.setdefault("enterkeyhint", "search")
            self.replace(element, values)
        if tag == "a" and "data-open-in" in values and "href" not in values:
            actions = next((parent for parent in reversed(self.stack) if "data-blume-page-actions" in parent.attrs), None)
            if actions:
                provider = values["data-open-in"]
                template = actions.attrs.get("data-i18n-chat-prompt")
                route = actions.attrs.get("data-md")
                if provider not in CHAT_URLS or not template or not route:
                    raise ValueError("Unrecognized Blume chat action; review the HTML compatibility transform")
                absolute = urljoin(self.site + "/", route)
                if urlsplit(absolute).netloc != urlsplit(self.site).netloc:
                    raise ValueError("Blume Markdown action must refer to this site")
                # Match encodeURIComponent used by the upstream client script.
                query = quote(template.replace("{url}", absolute), safe="~()*!.'")
                values["href"] = CHAT_URLS[provider] + query
                self.replace(element, values)
        if tag == "symbol" and values.get("id", "").startswith("blume-i-"):
            sprite = next((parent for parent in reversed(self.stack) if parent.tag == "svg"), None)
            if sprite and "hidden" in sprite.attrs and sprite.attrs.get("aria-hidden") == "true":
                sprite_attrs = sprite.attrs.copy()
                del sprite_attrs["hidden"]
                # SVG has no HTML hidden attribute. Symbols remain available to
                # <use> while their definition container occupies no layout.
                existing_style = (sprite_attrs.get("style") or "").rstrip("; ")
                sprite_attrs["style"] = existing_style + (";" if existing_style else "") + "display:none"
                self.replace(sprite, sprite_attrs)
        if tag not in VOID_TAGS and not self_closing:
            self.stack.append(element)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break


def repair_html(text, site):
    parser = BlumeHTML(text, site.rstrip("/"))
    parser.feed(text)
    parser.close()
    for start, (length, replacement) in sorted(parser.replacements.items(), reverse=True):
        text = text[:start] + replacement + text[start + length:]
    return text, len(parser.replacements)


def process_directory(directory, site, check=False):
    count = 0
    for path in sorted(directory.rglob("*.html")):
        # read_bytes avoids normalizing newlines outside the targeted tags.
        original = path.read_bytes().decode("utf-8")
        repaired, changes = repair_html(original, site)
        if changes:
            if check:
                raise ValueError(f"Unrepaired Blume HTML in {path}")
            path.write_bytes(repaired.encode("utf-8"))
            count += changes
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--site", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    site = urlsplit(args.site)
    if site.scheme not in ("http", "https") or not site.netloc or site.username or site.password or site.path not in ("", "/") or site.query or site.fragment:
        parser.error("site must be an HTTP(S) origin")
    count = process_directory(args.directory, args.site, args.check)
    print(f"Blume HTML compatibility: {'verified' if args.check else str(count) + ' start tags repaired'}.")


if __name__ == "__main__":
    main()
