import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from wiki_visibility import compile_ignore, visible_files, export_site
from wiki import validate
from test_wiki import article

class VisibilityTests(unittest.TestCase):
    def test_shared_pattern_contract(self):
        for case in json.loads(Path(__file__).with_name("wikiignore-cases.json").read_text(encoding="utf-8")):
            rules = compile_ignore(case["rules"])
            for name in case["hidden"]:
                self.assertTrue(any(r.fullmatch(name) for r in rules), name)
            for name in case["visible"]:
                self.assertFalse(any(r.fullmatch(name) for r in rules), name)

    def test_invalid_rules_fail_closed(self):
        for value in ["../secret/", "!docs/", "[ab].md", "docs\\file.md", "a//b", "/", "a" * 16385]:
            with self.assertRaises(ValueError):
                compile_ignore(value)

    def test_export_excludes_content_and_cannot_reuse_old_output(self):
        files = {".wikiignore": b"docs/hidden.md\nassets/hidden.png\n/*.md",
                 "README.md": b"ops", "docs/index.md": article(),
                 "docs/hidden.md": article(), "assets/hidden.png": b"image",
                 ".github/help.md": b"internal"}
        self.assertEqual(visible_files(files), ["docs/index.md"])
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "site"
            export_site(files, output)
            self.assertEqual([p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()], ["docs/index.md"])
            with self.assertRaises(FileExistsError):
                export_site(files, output)

    def test_hidden_articles_still_undergo_validation(self):
        for role, path in [("private", "projects/hidden.md"), ("public", "docs/hidden.md")]:
            files = {".wikiignore": (path + "\n").encode(), path: b"not an article"}
            self.assertTrue(validate(files, role))
        self.assertTrue(validate({".wikiignore": b"!unsupported"}, "public"))
