"""Loopback-only preview of a built static Wiki, with text MIME types for agents."""
import argparse
import re
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


SUPPORTED_HEADERS = {
    "content-type", "link", "access-control-allow-origin", "x-powered-by",
    "content-security-policy", "x-content-type-options",
}


def read_headers(directory):
    """Read Blume's static _headers subset, not the full Pages routing language."""
    path = Path(directory) / "_headers"
    if not path.is_file():
        return []
    rules = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace():
            name, separator, value = line.strip().partition(":")
            if (not rules or not separator or name.lower() not in SUPPORTED_HEADERS
                    or not value.strip() or any(ord(c) < 32 for c in value.strip())):
                raise ValueError(f"unsupported _headers directive at line {number}")
            rules[-1][1][name.lower()] = (name, value.strip())
        else:
            if not re.fullmatch(r"/[A-Za-z0-9._/*-]*", line) or "**" in line:
                raise ValueError(f"unsupported _headers path at line {number}")
            pattern = re.compile(re.escape(line).replace(r"\*", ".*") + r"\Z")
            rules.append((pattern, {}))
    return rules


class WikiHandler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".md": "text/markdown; charset=utf-8",
        ".mdx": "text/markdown; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".txt": "text/plain; charset=utf-8",
    }

    def __init__(self, *args, directory=None, header_rules=None, **kwargs):
        self.header_rules = read_headers(directory or ".") if header_rules is None else header_rules
        self.response_headers = {}
        self.response_status = None
        super().__init__(*args, directory=directory, **kwargs)

    def send_head(self):
        self.response_headers = {}
        self.response_status = None
        request_path = unquote(urlsplit(self.path).path)
        if ("\\" in request_path or "\x00" in request_path
                or any(part in {".", ".."} for part in request_path.split("/"))):
            self.send_error(404, "File not found")
            return None
        try:
            root = Path(self.directory).resolve()
            target = Path(self.translate_path(self.path)).resolve()
            if target.is_dir():
                for name in ("index.html", "index.htm"):
                    index = target / name
                    if index.is_file():
                        target = index.resolve()
                        break
        except (OSError, ValueError):
            self.send_error(404, "File not found")
            return None
        if not target.is_relative_to(root):
            self.send_error(404, "File not found")
            return None
        for pattern, headers in self.header_rules:
            if pattern.fullmatch(request_path):
                self.response_headers.update(headers)
        return super().send_head()

    def send_response(self, code, message=None):
        self.response_status = code
        super().send_response(code, message)

    def send_header(self, keyword, value):
        if (keyword.lower() == "content-type" and self.response_status == 200
                and "content-type" in self.response_headers):
            value = self.response_headers["content-type"][1]
        super().send_header(keyword, value)

    def end_headers(self):
        if self.response_status in {200, 304}:
            for key, (name, value) in self.response_headers.items():
                if key != "content-type":
                    super().send_header(name, value)
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404, "File not found")
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=4321)
    parser.add_argument("--directory", type=Path, required=True)
    args = parser.parse_args()
    directory = args.directory.resolve()
    if not (directory / "index.html").is_file():
        parser.error("directory must contain the built index.html")
    try:
        header_rules = read_headers(directory)
    except ValueError as error:
        parser.error(str(error))
    handler = partial(WikiHandler, directory=str(directory), header_rules=header_rules)
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
