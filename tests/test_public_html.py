"""Regression coverage for the generated HTML shell, not the source articles."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import sys
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from public_html import CHAT_URLS, process_directory, repair_html


class Tags(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class PublicHTML(unittest.TestCase):
    site = "https://wiki.example.com"

    def test_search_keeps_aria_relationships_and_mobile_search_hint(self):
        original = '<input data-blume-search-input type="search" role="combobox" aria-expanded="false" aria-controls="results"><ul id="results" role="listbox"></ul>'
        repaired, count = repair_html(original, self.site)
        self.assertEqual(count, 1)
        attrs = Tags(repaired).tags[0][1]
        self.assertEqual(attrs["type"], "text")
        self.assertEqual(attrs["role"], "combobox")
        self.assertEqual(attrs["enterkeyhint"], "search")
        self.assertEqual(attrs["aria-controls"], "results")
        self.assertEqual(attrs["aria-expanded"], "false")

    def test_static_chat_links_contain_nested_markdown_url_and_localized_prompt(self):
        template = '読んでください: {url} & "確認"'
        links = ''.join(f'<a data-open-in="{key}" target="_blank" rel="noreferrer">{key}</a>' for key in CHAT_URLS)
        original = f'<div data-blume-page-actions data-md="/research/ai/findings.md" data-i18n-chat-prompt="{escape(template, quote=True)}"><div>{links}</div></div>'
        repaired, count = repair_html(original, self.site)
        self.assertEqual(count, 6)
        anchors = [attrs for tag, attrs in Tags(repaired).tags if tag == "a"]
        for attrs in anchors:
            with self.subTest(provider=attrs["data-open-in"]):
                self.assertTrue(attrs["href"].startswith(CHAT_URLS[attrs["data-open-in"]]))
                query = parse_qs(urlsplit(attrs["href"]).query)
                key = "prompt" if attrs["data-open-in"] == "chatgpt" else "text" if attrs["data-open-in"] == "cursor" else "q"
                self.assertEqual(query[key], [template.replace("{url}", self.site + "/research/ai/findings.md")])
                self.assertEqual(attrs["target"], "_blank")

    def test_sprite_stays_hidden_and_symbol_references_remain(self):
        original = '<svg aria-hidden="true" hidden xmlns="http://www.w3.org/2000/svg"><symbol id="blume-i-search" viewBox="0 0 24 24"><path d="M1 1"/></symbol></svg><svg><use href="#blume-i-search"/></svg>'
        repaired, count = repair_html(original, self.site)
        self.assertEqual(count, 1)
        attrs = Tags(repaired).tags[0][1]
        self.assertNotIn("hidden", attrs)
        self.assertIn("display:none", attrs["style"])
        self.assertEqual(attrs["aria-hidden"], "true")
        self.assertIn('<symbol id="blume-i-search" viewBox="0 0 24 24">', repaired)
        self.assertIn('<use href="#blume-i-search"/>', repaired)

    def test_preserves_non_blume_markup_existing_links_and_raw_text(self):
        fake = '<input data-blume-search-input type="search" role="combobox">'
        original = ('<!doctype html>\r\n<p title="a > b">日本語 &amp; 本文</p>\r\n'
                    '<input type="search" role="combobox">'
                    '<svg hidden aria-hidden="true"><symbol id="other"/></svg>'
                    '<a data-open-in="chatgpt" target="_blank">outside</a>'
                    '<div data-blume-page-actions><a data-open-in="chatgpt" href="/existing?x=1&amp;y=2" target="_blank">existing</a></div>'
                    f'<script>const example = `{fake}`;</script>'
                    f'<style>/* {fake} */</style><!-- {fake} -->'
                    f'<pre>{escape(fake)}</pre>')
        self.assertEqual(repair_html(original, self.site), (original, 0))

    def test_idempotence_and_check_mode_refuses_unrepaired_html(self):
        original = '<input data-blume-search-input type="search" role="combobox">'
        repaired, _ = repair_html(original, self.site)
        self.assertEqual(repair_html(repaired, self.site), (repaired, 0))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "index.html"
            path.write_text(original, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unrepaired"):
                process_directory(root, self.site, check=True)
            self.assertEqual(path.read_text(encoding="utf-8"), original)
            self.assertEqual(process_directory(root, self.site), 1)
            self.assertEqual(process_directory(root, self.site, check=True), 0)

    def test_offsets_preserve_unicode_line_separators_and_crlf_content(self):
        prefix = '<p>日本語\u2028段落\rbare CR\r\nnext line</p>\r\n'
        original = prefix + '<input data-blume-search-input type="search" role="combobox">'
        repaired, count = repair_html(original, self.site)
        self.assertEqual(count, 1)
        self.assertTrue(repaired.startswith(prefix))
        self.assertEqual(Tags(repaired).tags[-1][1]["type"], "text")

    def test_unknown_provider_or_cross_origin_markdown_fails_closed(self):
        for provider, route in [("new-provider", "/index.md"), ("chatgpt", "https://other.example/index.md")]:
            with self.subTest(provider=provider, route=route):
                original = f'<div data-blume-page-actions data-md="{route}" data-i18n-chat-prompt="Read {{url}}"><a data-open-in="{provider}">chat</a></div>'
                with self.assertRaises(ValueError):
                    repair_html(original, self.site)


if __name__ == "__main__":
    unittest.main()
