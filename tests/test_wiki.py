import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from wiki import Invalid, frontmatter, git, snapshot, validate, working_files
from classifications import REGISTRY, allocate, empty_registry, encode_registry

ARTICLE_ID = "90b7bb5b-e4b2-41dc-8ab3-c6f6919f8d4b"
SECOND_ID = "7dcff9c6-24cc-4e80-a178-13c82c7ab9f4"

def registry_fixture():
    registry = empty_registry()
    for parent, name in [("", "General"), ("1", "Guides"), ("1-1", "Introduction")]:
        registry, _ = allocate(registry, parent, name)
    return encode_registry(registry)

def article(body="# Example\n", article_id=ARTICLE_ID, visibility="public", status="approved", classification="1-1-1"):
    return (
        "---\n" + f"id: {article_id}\n" + "title: Example\ncategory: guide\n"
        + f"classification: {classification}\n"
        + 'tags: ["wiki"]\n' + f"status: {status}\nvisibility: {visibility}\n"
        "created: 2026-11-10\nupdated: 2026-11-10\nevidence: confirmed\n---\n" + body
    ).encode("utf-8")

def base():
    return {"wiki.json": b'{"schema_version":1,"role":"public"}', REGISTRY: registry_fixture(), "docs/index.md": article()}

class WikiValidation(unittest.TestCase):
    def test_public_minimum(self):
        self.assertEqual(validate(base(), "public"), [])

    def test_private_draft(self):
        self.assertEqual(validate({REGISTRY: registry_fixture(), "memory/note.md": article(visibility="private", status="draft")}, "private"), [])

    def test_duplicate_id(self):
        files = base()
        files["docs/second.md"] = article()
        self.assertTrue(any("duplicate article id" in e for e in validate(files, "public")))

    def test_required_frontmatter(self):
        files = base()
        files["docs/missing.md"] = b"# Missing\n"
        self.assertTrue(any("missing frontmatter" in e for e in validate(files, "public")))

    def test_strict_metadata(self):
        original = article().decode()
        for old, new in [
            ("updated: 2026-11-10", "updated: 2026-02-30"),
            ("updated: 2026-11-10", "updated: 2026-11-09"),
            ("title: Example", "title: Example\ntitle: Duplicate"),
            ("evidence: confirmed", "evidence: guess"),
            ('tags: ["wiki"]', 'tags: ["wiki", "wiki"]'),
            ("id: " + ARTICLE_ID, "id: invalid"),
        ]:
            with self.subTest(new=new), self.assertRaises(Invalid):
                frontmatter(original.replace(old, new))

    def test_indented_tags(self):
        value = article().decode().replace('tags: ["wiki"]', "tags:\n  - wiki\n  - example")
        self.assertEqual(frontmatter(value)[0]["tags"], ["wiki", "example"])

    def test_public_requires_approved_public(self):
        for visibility, status in [("private", "approved"), ("public", "draft"), ("public", "review")]:
            files = base()
            files["docs/index.md"] = article(visibility=visibility, status=status)
            self.assertTrue(validate(files, "public"))

    def test_public_rejects_nonallowlisted_files(self):
        for path in ["memory/note.md", "docs/raw.zip", ".env", "docs/reference/secret.txt"]:
            files = base()
            files[path] = b"synthetic"
            self.assertTrue(any("allowlist" in e for e in validate(files, "public")), path)

    def test_case_collision(self):
        files = base()
        files["docs/Index.md"] = article(article_id=SECOND_ID)
        self.assertTrue(any("collision" in e for e in validate(files, "public")))

    def test_relative_link_and_anchor(self):
        files = base()
        files["docs/index.md"] = article("# Example\n[Next](topic.md#日本語)\n")
        files["docs/topic.md"] = article("# 日本語\n", article_id=SECOND_ID)
        self.assertEqual(validate(files, "public"), [])

    def test_broken_relative_link_and_anchor(self):
        for url in ["missing.md", "#absent", "../README.md", "../../outside.md",
                    "%2e%2e/%2e%2e/outside.md", "/docs/index.md", "C:\\secret.txt",
                    "index.md?query=1", "//example.com/path"]:
            files = base()
            files["docs/index.md"] = article(f"[Broken]({url})\n")
            self.assertTrue(validate(files, "public"), url)

    def test_private_link_boundary(self):
        files = base()
        files["docs/index.md"] = article("[Hidden](../memory/note.md)\n")
        self.assertTrue(validate(files, "public"))

    def test_literal_code_not_links(self):
        tick = chr(96)
        body = tick * 3 + "text\n[x](missing.md)\n" + tick * 3 + "\n" + tick + "[x](absent.md)" + tick
        files = base()
        files["docs/index.md"] = article(body)
        self.assertEqual(validate(files, "public"), [])

    def test_unsupported_markdown_is_rejected(self):
        for body in ['<img src="hidden.png">', "[link][ref]\n[ref]: secret.md", "[[wiki]]",
                     "[link](a path.md)", chr(96) * 3 + "\nunclosed",
                     "[x](javascript:alert)", "![x](https://example.com/image.png)"]:
            files = base()
            files["docs/index.md"] = article(body)
            self.assertTrue(validate(files, "public"), body)

    def test_assets_must_exist_and_have_matching_type(self):
        files = base()
        files["docs/index.md"] = article("![Diagram](../assets/picture.png)")
        self.assertTrue(validate(files, "public"))
        files["assets/picture.png"] = b"not a png"
        self.assertTrue(any("signature" in e for e in validate(files, "public")))
        files["assets/picture.png"] = b"\x89PNG\r\n\x1a\n" + b"synthetic"
        self.assertEqual(validate(files, "public"), [])

    def test_public_rejects_orphan_asset(self):
        files = base()
        files["assets/picture.png"] = b"\x89PNG\r\n\x1a\n"
        self.assertTrue(any("unreferenced" in e for e in validate(files, "public")))

    def test_obvious_credential_detection(self):
        files = base()
        files["docs/index.md"] = article("synthetic: " + "gh" + "p_" + "x" * 36)
        self.assertTrue(any("credential" in e for e in validate(files, "public")))

    def test_noncanonical_paths(self):
        for path in ["docs/../memory/a.md", "/docs/a.md", "docs\\a.md", "docs/a.md:stream",
                     "docs/.GIT/config.md", "docs/NUL.md", "docs/name. /a.md"]:
            self.assertTrue(validate({REGISTRY: registry_fixture(), path: article()}, "public"), path)

    def test_snapshot_ignores_dirty_worktree(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            git(repo, "init", "--quiet")
            (repo / "note.txt").write_text("committed", encoding="utf-8")
            git(repo, "add", "note.txt")
            git(repo, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Synthetic fixture")
            sha = git(repo, "rev-parse", "HEAD").decode().strip()
            (repo / "note.txt").write_text("dirty", encoding="utf-8")
            self.assertEqual(snapshot(repo, sha)["note.txt"], b"committed")
            self.assertEqual(working_files(repo)["note.txt"], b"dirty")
            with self.assertRaises(Invalid):
                snapshot(repo, "HEAD")

    def test_snapshot_rejects_symlink_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            git(repo, "init", "--quiet")
            (repo / "target.txt").write_text("../outside", encoding="utf-8")
            oid = git(repo, "hash-object", "-w", "target.txt").decode().strip()
            git(repo, "update-index", "--add", "--cacheinfo", "120000," + oid + ",link")
            git(repo, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Synthetic symlink")
            sha = git(repo, "rev-parse", "HEAD").decode().strip()
            with self.assertRaises(Invalid):
                snapshot(repo, sha)

if __name__ == "__main__":
    unittest.main()
