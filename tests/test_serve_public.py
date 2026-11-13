"""HTTP checks for the supported Blume preview header and path behavior."""
import functools
from contextlib import closing
import http.client
from http.server import ThreadingHTTPServer
from pathlib import Path
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from serve_public import WikiHandler, read_headers


class QuietHandler(WikiHandler):
    def log_message(self, *args):
        pass


class PreviewHTTP(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "dist"
        self.root.mkdir()
        (self.root / ".well-known").mkdir()
        (self.root / "articles").mkdir()
        (self.root / "index.html").write_text("<h1>Wiki</h1>", encoding="utf-8")
        (self.root / "articles/example.md").write_text("# 日本語", encoding="utf-8")
        (self.root / ".well-known/api-catalog").write_text('{"linkset":[]}', encoding="utf-8")
        (self.root / "_headers").write_text(
            '/*.md\n  Content-Type: text/markdown; charset=utf-8\n'
            '/*\n  X-Powered-By: Blume\n'
            '/\n  Link: </.well-known/api-catalog>; rel="api-catalog"\n'
            '/.well-known/api-catalog\n'
            '  Content-Type: application/linkset+json; profile="https://www.rfc-editor.org/info/rfc9727"\n'
            '/.well-known/api-catalog\n  Access-Control-Allow-Origin: *\n', encoding="utf-8")
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(
            QuietHandler, directory=str(self.root), header_rules=read_headers(self.root)))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.tmp.cleanup()

    def request(self, path, method="GET"):
        with closing(http.client.HTTPConnection("127.0.0.1", self.server.server_port)) as connection:
            connection.request(method, path)
            response = connection.getresponse()
            return response.status, response.headers, response.read()

    def test_catalog_type_cors_and_home_discovery(self):
        for method in ["GET", "HEAD"]:
            status, headers, body = self.request("/.well-known/api-catalog?check=1", method)
            self.assertEqual(status, 200)
            self.assertEqual(len(headers.get_all("Content-Type")), 1)
            self.assertEqual(headers.get_content_type(), "application/linkset+json")
            self.assertEqual(headers.get_param("profile"), "https://www.rfc-editor.org/info/rfc9727")
            self.assertEqual(headers["Access-Control-Allow-Origin"], "*")
            self.assertIsNone(headers["Link"])
            self.assertEqual(body, b'{"linkset":[]}' if method == "GET" else b"")
        status, headers, _ = self.request("/?check=1")
        self.assertEqual(status, 200)
        self.assertIn('rel="api-catalog"', headers["Link"])

    def test_nested_markdown_and_missing_routes(self):
        status, headers, body = self.request("/articles/example.md")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get_content_type(), "text/markdown")
        self.assertEqual(headers.get_content_charset(), "utf-8")
        self.assertEqual(body.decode("utf-8"), "# 日本語")
        for path in ["/missing.md", "/articles/", "/.well-known/", "/%2e%2e/index.html",
                     "/%00", "/bad%5cpath"]:
            with self.subTest(path=path):
                status, headers, _ = self.request(path)
                self.assertEqual(status, 404)
                self.assertEqual(headers.get_content_type(), "text/html")
                self.assertIsNone(headers["Link"])
                self.assertIsNone(headers["X-Powered-By"])

    def test_unsupported_directives_fail(self):
        for text in ["/\n  Content-Length: 1\n", "/\n  Set-Cookie: x=y\n",
                     "https://example.com/*\n  Link: x\n", "/:path\n  Link: x\n",
                     "/\n  ! Link\n", "  Link: x\n", "/\n  Link: x\x00y\n"]:
            with self.subTest(text=text):
                (self.root / "_headers").write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_headers(self.root)


if __name__ == "__main__":
    unittest.main()
