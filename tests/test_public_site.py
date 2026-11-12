"""Publication boundaries and optional real-Blume/HTTP integration checks."""
import base64
import functools
import http.server
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from public_site import prepare
from serve_public import WikiHandler
from wiki import Invalid


def article(title, body):
    return (f'---\nid: {uuid.uuid4()}\ntitle: "{title}"\ncategory: guide\n'
            'tags: ["test"]\nstatus: approved\nvisibility: public\n'
            'created: 2026-11-12\nupdated: 2026-11-12\nevidence: confirmed\n---\n'
            f'# {title}\n\n{body}\n')


class PublicSite(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "source"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("wiki.json", '{"schema_version":1,"role":"public"}')
        self.write(".wikiignore", "/*.md\ndocs/hidden.md\n")
        self.write("README.md", "ROOT_OPERATIONAL_MARKER")
        self.write("docs/index.md", article("入口", "HOME_BODY_MARKER\n\n[研究](research/index.md)"))
        self.write("docs/research/index.md", article("リサーチ", "[AI](ai/index.md)"))
        self.write("docs/research/ai/index.md", article("AI", "[検証記事](01-findings.md#日本語の検証)"))
        self.write("docs/research/ai/01-findings.md", article("検証記事", '## 日本語の検証\n\n公開本文のボラティリティ検証 MARKDOWN_BODY_MARKER\n\n'
                   '[入口](../../index.md)\n\n![図](../../../assets/pixel.png)\n\n`[例](missing.md)`'))
        self.write("docs/hidden.md", article("非表示", "HIDDEN_BODY_MARKER"))
        pixel = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=")
        self.write("assets/pixel.png", pixel)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value if isinstance(value, bytes) else value.encode("utf-8"))

    def test_filtered_export_rewrites_routes_and_keeps_code_examples(self):
        out = Path(self.tmp.name) / "prepared"
        manifest = prepare(self.root, out)
        self.assertEqual(len(manifest["pages"]), 4)
        body = (out / "export/docs/research/ai/01-findings.md").read_text(encoding="utf-8")
        self.assertIn('[入口](/)', body)
        self.assertIn('![図](/assets/pixel.png)', body)
        self.assertIn('`[例](missing.md)`', body)
        self.assertIn('slug: "/research/ai/01-findings"', body)
        self.assertFalse((out / "export/docs/hidden.md").exists())
        self.assertTrue((out / "public/assets/pixel.png").exists())

    def test_link_to_excluded_article_or_asset_fails(self):
        for url in ["hidden.md", "../assets/pixel.png"]:
            with self.subTest(url=url):
                self.write("docs/index.md", article("入口", f"[参照]({url})"))
                self.write(".wikiignore", "/*.md\ndocs/hidden.md\nassets/pixel.png\n")
                with self.assertRaisesRegex(Invalid, "exclusion"):
                    prepare(self.root, Path(self.tmp.name) / str(uuid.uuid4()))

    def test_private_or_unapproved_input_fails_even_if_hidden(self):
        self.write("docs/hidden.md", article("非表示", "hidden").replace("status: approved", "status: draft"))
        with self.assertRaisesRegex(Invalid, "public articles require"):
            prepare(self.root, Path(self.tmp.name) / "draft")
        self.write("wiki.json", '{"schema_version":1,"role":"private"}')
        with self.assertRaisesRegex(Invalid, "only a Public Wiki"):
            prepare(self.root, Path(self.tmp.name) / "private")

    def test_missing_home_and_colliding_routes_fail(self):
        self.write(".wikiignore", "/*.md\ndocs/index.md\n")
        with self.assertRaisesRegex(Invalid, "docs/index.md must be visible"):
            prepare(self.root, Path(self.tmp.name) / "no-home")
        self.write(".wikiignore", "/*.md\n")
        self.write("docs/research.md", article("重複", "duplicate"))
        with self.assertRaisesRegex(Invalid, "colliding public routes"):
            prepare(self.root, Path(self.tmp.name) / "collision")

    @unittest.skipUnless(os.environ.get("RUN_SITE_INTEGRATION") == "1", "set RUN_SITE_INTEGRATION=1 for real Blume build")
    def test_real_blume_static_html_markdown_search_and_http(self):
        generated = ROOT / ".generated"
        generated.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="smoke-", dir=generated) as tmp:
            output = Path(tmp) / "dist"
            command = [os.environ.get("WIKI_NODE", "node"), str(ROOT / "scripts/site.mjs"), "build", "--source", str(self.root), "--output", str(output)]
            subprocess.run(command, cwd=ROOT, check=True)
            handler = functools.partial(WikiHandler, directory=str(output))
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                origin = f"http://127.0.0.1:{server.server_port}"
                def get(path):
                    with urllib.request.urlopen(origin + path) as response:
                        self.assertEqual(response.status, 200)
                        if path.endswith(".md"):
                            self.assertEqual(response.headers.get_content_type(), "text/markdown")
                            self.assertEqual(response.headers.get_content_charset(), "utf-8")
                        return response.read().decode("utf-8")
                self.assertIn("HOME_BODY_MARKER", get("/"))
                html = get("/research/ai/01-findings/")
                self.assertIn("MARKDOWN_BODY_MARKER", html)
                self.assertIn('href="/"', html)
                self.assertEqual(html.count("<h1"), 1)
                self.assertIn("MARKDOWN_BODY_MARKER", get("/research/ai/01-findings.md"))
                self.assertIn("検証記事", get("/llms.txt"))
                self.assertIn("MARKDOWN_BODY_MARKER", get("/llms-full.txt"))
                self.assertIn("検証記事", get("/api/docs/pages.json"))
                self.assertIn("MARKDOWN_BODY_MARKER", get("/blume-search.json"))
                with urllib.request.urlopen(origin + "/assets/pixel.png") as response:
                    self.assertTrue(response.read().startswith(b"\x89PNG"))
                for path in output.rglob("*"):
                    if path.is_file():
                        data = path.read_bytes()
                        self.assertNotIn(b"HIDDEN_BODY_MARKER", data, str(path))
                        self.assertNotIn(b"ROOT_OPERATIONAL_MARKER", data, str(path))
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
            # Rebuilding after hiding an existing page must remove all its outputs.
            self.write(".wikiignore", "/*.md\ndocs/hidden.md\ndocs/research/ai/01-findings.md\n")
            self.write("docs/research/ai/index.md", article("AI", "まだ記事はありません。"))
            subprocess.run(command, cwd=ROOT, check=True)
            self.assertFalse((output / "research/ai/01-findings.md").exists())
            self.assertFalse((output / "research/ai/01-findings/index.html").exists())
            self.assertNotIn("MARKDOWN_BODY_MARKER", (output / "llms-full.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
