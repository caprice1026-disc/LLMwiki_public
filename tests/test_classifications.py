import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_wiki import ARTICLE_ID, SECOND_ID, article, base, registry_fixture
from classifications import (REGISTRY, RegistryError, allocate, atomic_update, empty_registry,
                             encode_registry, load_registry, numeric_key, registry_hash,
                             retire, validate_evolution, validate_registry)
from wiki import check_registry_base, git, validate

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"

class ClassificationTests(unittest.TestCase):
    def test_hierarchical_numbers_and_numeric_sort(self):
        registry = load_registry(registry_fixture())
        for i in range(2, 13):
            registry, code = allocate(registry, "1-1", "Topic " + str(i))
            self.assertEqual(code, "1-1-" + str(i))
        registry, code = allocate(registry, "1", "Second middle")
        self.assertEqual(code, "1-2")
        registry, code = allocate(registry, "1-2", "First topic")
        self.assertEqual(code, "1-2-1")
        registry["nodes"].reverse()
        codes = [n["code"] for n in load_registry(encode_registry(registry))["nodes"]]
        self.assertLess(codes.index("1-1-2"), codes.index("1-1-10"))
        self.assertEqual(sorted(["2-1-1", "10-1-1", "1-2-12"], key=numeric_key),
                         ["1-2-12", "2-1-1", "10-1-1"])

    def test_retirement_never_reuses_number(self):
        registry = load_registry(registry_fixture())
        registry, _ = retire(registry, "1-1-1")
        registry, code = allocate(registry, "1-1", "Introduction")
        self.assertEqual(code, "1-1-2")
        self.assertTrue(registry["nodes"][2]["retired"])
        self.assertEqual(registry["next"]["1-1"], 3)

    def test_retired_parent_and_active_descendants(self):
        registry = load_registry(registry_fixture())
        with self.assertRaises(RegistryError):
            retire(registry, "1")
        for code in ("1-1-1", "1-1", "1"):
            registry, _ = retire(registry, code)
        with self.assertRaises(RegistryError):
            allocate(registry, "1", "Disallowed")

    def test_shared_leaf_preserves_article_uuid_uniqueness(self):
        files = base()
        files["docs/another.md"] = article(article_id=SECOND_ID)
        self.assertEqual(validate(files, "public"), [])
        files["docs/another.md"] = article(article_id=ARTICLE_ID)
        self.assertTrue(any("duplicate article id" in e for e in validate(files, "public")))

    def test_article_code_is_required_and_registered(self):
        for code in ("1", "1-1", "01-1-1", "0-1-1", "1-1-2", "1-1-1-1"):
            files = base()
            files["docs/index.md"] = article(classification=code)
            self.assertTrue(validate(files, "public"), code)
        files = base()
        files["docs/index.md"] = article().replace(b"classification: 1-1-1\n", b"")
        self.assertTrue(any("missing fields" in e for e in validate(files, "public")))

    def test_archived_private_article_can_keep_retired_classification(self):
        registry, _ = retire(load_registry(registry_fixture()), "1-1-1")
        files = {REGISTRY: encode_registry(registry), "memory/note.md": article(status="archived", visibility="private")}
        self.assertEqual(validate(files, "private"), [])
        files["memory/note.md"] = article(status="draft", visibility="private")
        self.assertTrue(validate(files, "private"))

    def test_duplicate_code_and_node_identity_are_rejected(self):
        registry = load_registry(registry_fixture())
        duplicate = copy.deepcopy(registry)
        duplicate["nodes"].append(copy.deepcopy(duplicate["nodes"][-1]))
        with self.assertRaises(RegistryError):
            validate_registry(duplicate)
        duplicate = copy.deepcopy(registry)
        duplicate["nodes"][1]["id"] = duplicate["nodes"][0]["id"]
        with self.assertRaises(RegistryError):
            validate_registry(duplicate)

    def test_counter_gaps_and_duplicate_json_keys_are_rejected(self):
        registry = load_registry(registry_fixture())
        registry["next"]["1-1"] = 1
        with self.assertRaises(RegistryError):
            validate_registry(registry)
        with self.assertRaises(RegistryError):
            load_registry(b'{"schema_version":1,"schema_version":1}')
        registry = load_registry(registry_fixture())
        registry["nodes"][-1]["code"] = "1-1-2"
        registry["next"]["1-1"] = 3
        with self.assertRaises(RegistryError):
            validate_registry(registry)

    def test_history_cannot_be_deleted_or_reallocated(self):
        old = load_registry(registry_fixture())
        with self.assertRaisesRegex(RegistryError, "deleted"):
            validate_evolution(old, empty_registry())
        left, _ = allocate(old, "1-1", "Concurrent left")
        right, _ = allocate(old, "1-1", "Concurrent right")
        with self.assertRaisesRegex(RegistryError, "allocation conflict"):
            validate_evolution(left, right)
        tombstone, _ = retire(old, "1-1-1")
        with self.assertRaisesRegex(RegistryError, "cannot be reused"):
            validate_evolution(tombstone, old)

    def test_duplicate_active_sibling_names_fail(self):
        registry = load_registry(registry_fixture())
        with self.assertRaises(RegistryError):
            allocate(registry, "1-1", "introduction")

    def test_stale_hash_and_lock_refuse_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / REGISTRY
            before = registry_fixture()
            path.write_bytes(before)
            with self.assertRaisesRegex(RegistryError, "stale"):
                atomic_update(path, "0" * 64, lambda r: allocate(r, "1-1", "Next"), lambda _: None)
            self.assertEqual(path.read_bytes(), before)
            lock = path.with_name(path.name + ".lock")
            lock.write_text("synthetic owner")
            with self.assertRaisesRegex(RegistryError, "locked"):
                atomic_update(path, registry_hash(before), lambda r: allocate(r, "1-1", "Next"), lambda _: None)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(lock.read_text(), "synthetic owner")

    def test_failed_review_keeps_registry_and_removes_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / REGISTRY
            before = registry_fixture()
            path.write_bytes(before)
            def reject(_):
                raise RegistryError("review failed")
            with self.assertRaisesRegex(RegistryError, "review failed"):
                atomic_update(path, registry_hash(before), lambda r: allocate(r, "1-1", "Next"), reject)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual([p.name for p in path.parent.iterdir()], [REGISTRY])

    def test_uncooperative_edit_during_review_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / REGISTRY
            before = registry_fixture()
            path.write_bytes(before)
            def external_edit(_):
                path.write_bytes(b"external user edit")
            with self.assertRaisesRegex(RegistryError, "outside the lock"):
                atomic_update(path, registry_hash(before), lambda r: allocate(r, "1-1", "Next"), external_edit)
            self.assertEqual(path.read_bytes(), b"external user edit")

    def test_concurrent_processes_cannot_both_allocate_from_one_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / REGISTRY
            data = registry_fixture()
            path.write_bytes(data)
            program = (
                "import sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
                "from classifications import *\n"
                "try:\n"
                " print(atomic_update(Path(sys.argv[2]),sys.argv[3],"
                "lambda r: allocate(r,'1-1',sys.argv[4]),lambda d: None))\n"
                "except RegistryError as e:\n"
                " print(str(e)); sys.exit(2)\n"
            )
            children = [subprocess.Popen([sys.executable, "-c", program, str(SCRIPTS), str(path),
                                          registry_hash(data), name], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                        for name in ("Process A", "Process B")]
            outputs = [p.communicate(timeout=20) for p in children]
            self.assertEqual(sorted(p.returncode for p in children), [0, 2], outputs)
            registry = load_registry(path.read_bytes())
            self.assertEqual(len(registry["nodes"]), 4)
            self.assertEqual(registry["next"]["1-1"], 3)

    def test_base_ref_detects_independent_checkout_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            old = load_registry(registry_fixture())
            accepted, _ = allocate(old, "1-1", "Accepted allocation")
            other, _ = allocate(old, "1-1", "Other checkout")
            git(repo, "init", "--quiet")
            (repo / REGISTRY).write_bytes(encode_registry(accepted))
            git(repo, "add", REGISTRY)
            git(repo, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Synthetic registry")
            git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
            with self.assertRaisesRegex(RegistryError, "allocation conflict"):
                check_registry_base(repo, encode_registry(other))
            check_registry_base(repo, encode_registry(accepted))

    def test_cli_add_list_retire_and_stale_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            git(repo, "init", "--quiet")
            shutil.copytree(SCRIPTS, repo / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            (repo / "wiki.json").write_text('{"schema_version":1,"role":"private"}')
            (repo / ".gitignore").write_text("*.lock\n.classification-*.tmp\n__pycache__/\n")
            (repo / REGISTRY).write_bytes(encode_registry(empty_registry()))
            def run(*args):
                return subprocess.run([sys.executable, str(repo / "scripts/wiki.py"), *args],
                                      capture_output=True, text=True, encoding="utf-8")
            listing = run("classify-list")
            self.assertEqual(listing.returncode, 0, listing.stderr)
            token = json.loads(listing.stdout)["sha256"]
            added = run("classify-add", "--parent", "root", "--name", "General", "--expect", token)
            self.assertEqual(added.returncode, 0, added.stderr)
            self.assertEqual(json.loads(added.stdout)["code"], "1")
            stale = run("classify-add", "--parent", "root", "--name", "Stale", "--expect", token)
            self.assertNotEqual(stale.returncode, 0)
            retired = run("classify-retire", "--code", "1", "--expect", json.loads(added.stdout)["sha256"])
            self.assertEqual(retired.returncode, 0, retired.stderr)
            again = run("classify-add", "--parent", "root", "--name", "Next", "--expect", json.loads(retired.stdout)["sha256"])
            self.assertEqual(json.loads(again.stdout)["code"], "2")
            checked = run("check")
            self.assertEqual(checked.returncode, 0, checked.stderr)

if __name__ == "__main__":
    unittest.main()
