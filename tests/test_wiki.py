import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from wiki import Invalid, frontmatter, git, snapshot, validate, working_files
from classifications import REGISTRY, allocate, empty_registry, encode_registry

ARTICLE_ID = "90b7bb5b-e4b2-41dc-8ab3-c6f6919f8d4b"
SECOND_ID = "7dcff9c6-24cc-4e80-a178-13c82c7ab9f4"

def registry_fixture(article_ids=(ARTICLE_ID, SECOND_ID)):
    registry = empty_registry()
    for parent, name in [("", "General"), ("1", "Guides")]:
        registry, _ = allocate(registry, parent, name)
    for number, article_id in enumerate(article_ids, 1):
        name = "Introduction" if number == 1 else "Document " + str(number)
        registry, _ = allocate(registry, "1-1", name, article_id)
    return encode_registry(registry)


def article(body="# Example\n", article_id=ARTICLE_ID, visibility="public", status="approved", classification=None):
    if classification is None:
        classification = "1-1-2" if article_id == SECOND_ID else "1-1-1"
    return (
        "---\n" + f"id: {article_id}\n" + "title: Example\ncategory: guide\n"
        + f"classification: {classification}\n"
        + 'tags: ["wiki"]\n' + f"status: {status}\nvisibility: {visibility}\n"
        "created: 2026-11-10\nupdated: 2026-11-10\nevidence: confirmed\n---\n" + body
    ).encode("utf-8")

def base():
    return {"wiki.json": b'{"schema_version":1,"role":"public"}', REGISTRY: registry_fixture(), "docs/index.md": article()}

class WikiValidation(unittest.TestCase):
    def test_source_registry_is_optional_and_validated_for_both_roles(self):
        for role, path in [("public", "docs/index.md"), ("private", "projects/index.md")]:
            files = {REGISTRY: registry_fixture(), path: article()}
            self.assertEqual(validate(files, role), [])
            sources = {"schema_version": 1, "articles": [{"article_id": ARTICLE_ID, "sources": [
                {"url": "https://example.org/research", "ref": "v1", "checked": "2026-10-01", "reproduction": "not-run"}
            ]}]}
            files["source-registry.json"] = json.dumps(sources).encode()
            self.assertEqual(validate(files, role), [])
            sources["articles"][0]["article_id"] = SECOND_ID
            files["source-registry.json"] = json.dumps(sources).encode()
            self.assertTrue(any("source-registry.json" in e for e in validate(files, role)))

    def test_sources_backlinks_and_rename_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            git(repo, "init", "--quiet")
            (repo / "projects").mkdir()
            (repo / "wiki.json").write_text('{"schema_version":1,"role":"private"}', encoding="utf-8")
            (repo / REGISTRY).write_bytes(registry_fixture())
            (repo / "projects/one.md").write_bytes(article("# Example\n"))
            (repo / "projects/two.md").write_bytes(article(
                "[One](one.md#example)\n`[Literal](one.md)`\n", article_id=SECOND_ID))
            script = Path(__file__).resolve().parents[1] / "scripts/wiki.py"
            def run(*args):
                result = subprocess.run([sys.executable, "-X", "utf8", "-B", str(script), *args,
                                         "--root", str(repo)], capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(result.returncode, 0, result.stderr)
                return json.loads(result.stdout)
            empty = run("sources", "--article-id", ARTICLE_ID)
            self.assertEqual(empty["articles"][0]["sources"], [])
            source = {"url": "https://example.org/source", "ref": "v1", "checked": "2026-10-01", "reproduction": "not-run"}
            (repo / "source-registry.json").write_text(json.dumps({"schema_version": 1, "articles": [
                {"article_id": ARTICLE_ID, "sources": [source]}]}), encoding="utf-8")
            listed = run("sources", "--article-id", ARTICLE_ID)["articles"][0]
            self.assertEqual(listed["updated"], "2026-11-10")
            self.assertEqual(listed["sources"][0]["checked"], "2026-10-01")
            refs = run("backlinks", "--path", "projects/one.md")["references"]
            self.assertEqual(refs, [{"source_path": "projects/two.md", "url": "one.md#example", "image": False}])
            before = run("classify-list")
            renamed = run("classify-rename", "--code", "1-1-1", "--name", "New name",
                          "--reason", "Clearer label", "--date", "2026-11-12", "--expect", before["sha256"])
            after = run("classify-list")
            self.assertEqual(renamed["code"], "1-1-1")
            self.assertEqual(after["nodes"][-1]["id"], before["nodes"][-1]["id"])
            self.assertEqual(after["rename_history"][-1]["new_name"], "New name")
            self.assertEqual(after["next"], before["next"])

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

    def test_multiline_code_and_fence_text_are_literals(self):
        bodies = [
            "`literal begins\n[Hidden](missing.md)\nliteral ends`\n",
            "~~~text\n~~~not-a-closing-fence\n[Hidden](missing.md)\n~~~also-not-closing\n~~~\n",
            "``code with ` inside\n[Hidden](missing.md)``\n",
        ]
        for body in bodies:
            files = base()
            files["docs/index.md"] = article(body)
            self.assertEqual(validate(files, "public"), [], body)
        files["docs/index.md"] = article(bodies[0] + "[Visible](missing.md)\n")
        self.assertTrue(any("missing link" in error for error in validate(files, "public")))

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
