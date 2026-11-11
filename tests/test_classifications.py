import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

from test_wiki import ARTICLE_ID, SECOND_ID, article, base, registry_fixture as all_documents
from classifications import (REGISTRY, RegistryError, allocate, atomic_update, empty_registry,
                             encode_registry, load_registry, numeric_key, registry_hash,
                             rename, retire, record_migration, validate_evolution, validate_registry)
from wiki import check_registry_base, git, validate

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"

def registry_fixture():
    return all_documents((ARTICLE_ID,))


def legacy_fixture():
    reg = load_registry(registry_fixture())
    reg["schema_version"] = 1
    reg.pop("migration")
    reg.pop("rename_history")
    for node in reg["nodes"]:
        node.pop("article_id", None)
    return reg


class ClassificationTests(unittest.TestCase):
    def test_project_theme_document_numbering(self):
        reg = empty_registry()
        reg, project = allocate(reg, "", "Example project")
        reg, btc = allocate(reg, project, "First theme")
        reg, first = allocate(reg, btc, "BTC document", ARTICLE_ID)
        reg, weather = allocate(reg, project, "Second theme")
        weather_ids = [str(uuid.uuid4()) for _ in range(3)]
        numbers = []
        for article_id in weather_ids:
            reg, code = allocate(reg, weather, "Weather document", article_id)
            numbers.append(code)
        self.assertEqual(first, "1-1-1")
        self.assertEqual(numbers, ["1-2-1", "1-2-2", "1-2-3"])
        reg, second = allocate(reg, btc, "Second BTC document", SECOND_ID)
        self.assertEqual(second, "1-1-2")
        reg, other = allocate(reg, "", "Another project")
        self.assertEqual(other, "2")
        self.assertEqual(reg["next"]["1-2"], 4)

    def test_document_allocation_requires_unique_uuid_even_after_retirement(self):
        reg = load_registry(registry_fixture())
        for article_id in (None, "invalid", ARTICLE_ID):
            with self.subTest(article_id=article_id), self.assertRaises(RegistryError):
                allocate(reg, "1-1", "Next", article_id)
        reg, _ = retire(reg, "1-1-1")
        with self.assertRaisesRegex(RegistryError, "already has"):
            allocate(reg, "1-1", "Replacement", ARTICLE_ID)
        with self.assertRaisesRegex(RegistryError, "only allowed"):
            allocate(reg, "1", "Theme", SECOND_ID)

    def test_shared_document_number_is_rejected_for_active_and_archived_articles(self):
        for status in ("approved", "archived"):
            files = {REGISTRY: registry_fixture(), "projects/one.md": article(),
                     "projects/two.md": article(article_id=SECOND_ID, classification="1-1-1", status=status)}
            self.assertTrue(any("different article UUID" in e for e in validate(files, "private")))

    def test_document_owner_is_immutable_and_duplicate_reservations_fail(self):
        old = load_registry(registry_fixture())
        changed = copy.deepcopy(old)
        changed["nodes"][-1]["article_id"] = SECOND_ID
        with self.assertRaisesRegex(RegistryError, "cannot be reassigned"):
            validate_evolution(old, changed)
        reg = load_registry(all_documents())
        reg["nodes"][-1]["article_id"] = ARTICLE_ID
        with self.assertRaisesRegex(RegistryError, "already has"):
            validate_registry(reg)

    def test_legacy_registry_requires_explicit_audited_migration(self):
        for old in (legacy_fixture(), rename(legacy_fixture(), "1", "Legacy project", "Clarify", "2026-11-12")[0]):
            self.assertTrue(any("migrate legacy" in e for e in validate({REGISTRY: encode_registry(old)}, "private")))
            current = load_registry(all_documents())
            mappings = [{"article_id": ARTICLE_ID, "old_code": "1-1-1", "new_code": "1-1-1"},
                        {"article_id": SECOND_ID, "old_code": "1-1-1", "new_code": "1-1-2"}]
            migrated = record_migration(old, current, mappings, "Use project/theme/document numbers", "2026-11-12")
            validate_evolution(old, migrated)
            self.assertEqual(load_registry(encode_registry(migrated)), migrated)
            self.assertEqual(migrated["migration"]["previous_registry"], old)
            with self.assertRaisesRegex(RegistryError, "exact base"):
                validate_evolution(old, current)
            wrong_base = copy.deepcopy(old)
            wrong_base["nodes"][0]["id"] = str(uuid.uuid4())
            with self.assertRaisesRegex(RegistryError, "exact base"):
                validate_evolution(wrong_base, migrated)
            edited = copy.deepcopy(migrated)
            edited["migration"]["reason"] = "Rewritten reason"
            with self.assertRaisesRegex(RegistryError, "migration history"):
                validate_evolution(migrated, edited)
            continued, _ = allocate(migrated, "1-1", "Later document", str(uuid.uuid4()))
            continued, _ = rename(continued, "1", "Renamed project", "Clarify", "2026-11-12")
            validate_evolution(migrated, continued)

    def test_migration_rejects_wrong_uuid_missing_code_and_duplicate_mapping(self):
        old, current = legacy_fixture(), load_registry(registry_fixture())
        valid = {"article_id": ARTICLE_ID, "old_code": "1-1-1", "new_code": "1-1-1"}
        for field, value in (("article_id", SECOND_ID), ("old_code", "1-1-99"), ("new_code", "1-1-99")):
            mapping = {**valid, field: value}
            with self.subTest(field=field), self.assertRaises(RegistryError):
                record_migration(old, current, [mapping], "Migrate", "2026-11-12")
        with self.assertRaisesRegex(RegistryError, "duplicate migration"):
            record_migration(old, current, [valid, valid], "Migrate", "2026-11-12")

    def test_migration_base_check_covers_all_articles_and_preserves_uuids(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            git(repo, "init", "--quiet")
            (repo / "wiki.json").write_text('{"schema_version":1,"role":"private"}')
            (repo / "projects").mkdir()
            old = legacy_fixture()
            (repo / REGISTRY).write_bytes(encode_registry(old))
            (repo / "projects/one.md").write_bytes(article())
            (repo / "projects/two.md").write_bytes(article(article_id=SECOND_ID, classification="1-1-1"))
            git(repo, "add", ".")
            git(repo, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Legacy articles")
            git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
            mappings = [{"article_id": ARTICLE_ID, "old_code": "1-1-1", "new_code": "1-1-1"},
                        {"article_id": SECOND_ID, "old_code": "1-1-1", "new_code": "1-1-2"}]
            current = load_registry(all_documents())
            migrated = record_migration(old, current, mappings, "Migrate", "2026-11-12")
            (repo / "projects/two.md").write_bytes(article(article_id=SECOND_ID))
            check_registry_base(repo, encode_registry(migrated))
            partial = record_migration(old, current, mappings[:1], "Migrate", "2026-11-12")
            with self.assertRaisesRegex(RegistryError, "cover every"):
                check_registry_base(repo, encode_registry(partial))
            (repo / "projects/two.md").unlink()
            git(repo, "add", "-u")
            with self.assertRaisesRegex(RegistryError, "preserve every"):
                check_registry_base(repo, encode_registry(migrated))

    def test_hierarchical_numbers_and_numeric_sort(self):
        registry = load_registry(registry_fixture())
        for i in range(2, 13):
            registry, code = allocate(registry, "1-1", "Topic " + str(i), article_id=str(uuid.uuid4()))
            self.assertEqual(code, "1-1-" + str(i))
        registry, code = allocate(registry, "1", "Second middle")
        self.assertEqual(code, "1-2")
        registry, code = allocate(registry, "1-2", "First topic", article_id=str(uuid.uuid4()))
        self.assertEqual(code, "1-2-1")
        registry["nodes"].reverse()
        codes = [n["code"] for n in load_registry(encode_registry(registry))["nodes"]]
        self.assertLess(codes.index("1-1-2"), codes.index("1-1-10"))
        self.assertEqual(sorted(["2-1-1", "10-1-1", "1-2-12"], key=numeric_key),
                         ["1-2-12", "2-1-1", "10-1-1"])

    def test_retirement_never_reuses_number(self):
        registry = load_registry(registry_fixture())
        registry, _ = retire(registry, "1-1-1")
        registry, code = allocate(registry, "1-1", "Introduction", article_id=str(uuid.uuid4()))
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

    def test_document_numbers_preserve_article_uuid_uniqueness(self):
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
        left, _ = allocate(old, "1-1", "Concurrent left", article_id=str(uuid.uuid4()))
        right, _ = allocate(old, "1-1", "Concurrent right", article_id=str(uuid.uuid4()))
        with self.assertRaisesRegex(RegistryError, "allocation conflict"):
            validate_evolution(left, right)
        tombstone, _ = retire(old, "1-1-1")
        with self.assertRaisesRegex(RegistryError, "cannot be reused"):
            validate_evolution(tombstone, old)

    def test_duplicate_active_sibling_names_fail(self):
        registry = load_registry(registry_fixture())
        with self.assertRaises(RegistryError):
            allocate(registry, "1", "guides")

    def test_first_rename_upgrades_v1_and_preserves_identity_and_counters(self):
        old = legacy_fixture()
        before = copy.deepcopy(old)
        updated, code = rename(old, "1-1-1", "Getting started", "Clarify scope", "2026-11-12")
        self.assertEqual(old, before)
        self.assertEqual(old["schema_version"], 1)
        self.assertNotIn("rename_history", old)
        self.assertEqual(updated["schema_version"], 2)
        self.assertEqual(code, "1-1-1")
        self.assertEqual(updated["revision"], old["revision"] + 1)
        self.assertEqual(updated["next"], old["next"])
        for original, current in zip(old["nodes"], updated["nodes"]):
            self.assertEqual({k: v for k, v in original.items() if k != "name"},
                             {k: v for k, v in current.items() if k != "name"})
        self.assertEqual(updated["rename_history"], [{"code": code, "old_name": "Introduction",
                                                    "new_name": "Getting started", "reason": "Clarify scope",
                                                    "date": "2026-11-12"}])
        self.assertEqual(load_registry(encode_registry(updated)), updated)
        self.assertEqual(load_registry(encode_registry(old)), old)
        validate_evolution(old, updated)

    def test_repeated_renames_and_other_operations_keep_the_history(self):
        old = load_registry(registry_fixture())
        first, _ = rename(old, "1-1-1", "First name", "First revision", "2026-11-12")
        second, _ = rename(first, "1", "Knowledge", "Clarify root", "2026-11-12")
        third, _ = rename(second, "1-1-1", "Final name", "Second revision", "2026-11-13")
        updated, code = allocate(third, "1-1", "Second topic", article_id=str(uuid.uuid4()))
        updated, _ = retire(updated, code)
        self.assertEqual(updated["rename_history"][:1], first["rename_history"])
        self.assertEqual(updated["rename_history"][-1]["old_name"], "First name")
        self.assertEqual(updated["revision"], old["revision"] + 5)
        validate_evolution(old, updated)
        validate_evolution(first, updated)
        validate_evolution(third, updated)

    def test_rename_requires_a_real_date_and_trimmed_reason(self):
        registry = load_registry(registry_fixture())
        for reason in ("", " ", " leading", "trailing ", "two\nlines", "two\u2028lines", None):
            with self.subTest(reason=reason), self.assertRaisesRegex(RegistryError, "reason"):
                rename(registry, "1-1-1", "New", reason, "2026-11-12")
        for date in ("2026-02-30", "2026-1-12", "0000-01-01", "2026-11-12T00:00:00", None):
            with self.subTest(date=date), self.assertRaisesRegex(RegistryError, "date"):
                rename(registry, "1-1-1", "New", "Clarify scope", date)

    def test_rename_rejects_retired_missing_duplicate_and_unchanged_names(self):
        registry = load_registry(registry_fixture())
        with self.assertRaisesRegex(RegistryError, "change"):
            rename(registry, "1-1-1", "Introduction", "No change", "2026-11-12")
        with self.assertRaisesRegex(RegistryError, "active"):
            rename(registry, "9", "New", "Missing", "2026-11-12")
        retired, _ = retire(registry, "1-1-1")
        with self.assertRaisesRegex(RegistryError, "active"):
            rename(retired, "1-1-1", "New", "Retired", "2026-11-12")
        siblings, _ = allocate(registry, "1", "Other")
        with self.assertRaisesRegex(RegistryError, "duplicate active"):
            rename(siblings, "1-1", "OTHER", "Duplicate", "2026-11-12")

    def test_history_rejects_malformed_or_disconnected_entries(self):
        old = load_registry(registry_fixture())
        renamed, _ = rename(old, "1-1-1", "First", "Clarify", "2026-11-12")
        renamed, _ = rename(renamed, "1-1-1", "Final", "Clarify again", "2026-11-12")
        for field, value in (("code", "9"), ("reason", ""), ("date", "2026-02-30"),
                             ("old_name", "Different start"), ("new_name", "Different end")):
            invalid = copy.deepcopy(renamed)
            invalid["rename_history"][1][field] = value
            with self.subTest(field=field), self.assertRaises(RegistryError):
                validate_registry(invalid)
        invalid = copy.deepcopy(renamed)
        invalid["rename_history"][0]["extra"] = "unexpected"
        with self.assertRaises(RegistryError):
            validate_registry(invalid)
        invalid = copy.deepcopy(renamed)
        invalid["revision"] -= 1
        with self.assertRaisesRegex(RegistryError, "revision"):
            validate_registry(invalid)
        invalid = copy.deepcopy(renamed)
        invalid["nodes"][-1]["name"] = "Unrecorded"
        with self.assertRaisesRegex(RegistryError, "does not match"):
            validate_registry(invalid)

    def test_evolution_rejects_direct_name_changes_and_v1_upgrade_with_false_origin(self):
        old = load_registry(registry_fixture())
        edited = copy.deepcopy(old)
        edited["nodes"][-1]["name"] = "Unrecorded"
        with self.assertRaisesRegex(RegistryError, "without rename history"):
            validate_evolution(old, edited)
        upgraded, _ = rename(old, "1-1-1", "New", "Clarify", "2026-11-12")
        upgraded["rename_history"][0]["old_name"] = "Invented origin"
        validate_registry(upgraded)
        with self.assertRaisesRegex(RegistryError, "rename conflict"):
            validate_evolution(old, upgraded)

    def test_evolution_rejects_history_tampering_deletion_and_schema_rollback(self):
        old = legacy_fixture()
        first, _ = rename(old, "1-1-1", "First", "Clarify", "2026-11-12")
        second, _ = rename(first, "1-1-1", "Final", "Clarify again", "2026-11-12")
        edited = copy.deepcopy(second)
        edited["rename_history"][0]["reason"] = "Rewrite past reasoning"
        validate_registry(edited)
        with self.assertRaisesRegex(RegistryError, "modified or deleted"):
            validate_evolution(first, edited)
        deleted = copy.deepcopy(second)
        deleted["rename_history"] = deleted["rename_history"][1:]
        deleted["revision"] -= 1
        validate_registry(deleted)
        with self.assertRaisesRegex(RegistryError, "modified or deleted"):
            validate_evolution(first, deleted)
        rollback = copy.deepcopy(first)
        rollback.pop("rename_history")
        rollback["schema_version"] = 1
        rollback["revision"] -= 1
        validate_registry(rollback)
        with self.assertRaisesRegex(RegistryError, "schema cannot move backwards"):
            validate_evolution(first, rollback)

    def test_evolution_rejects_rename_after_base_retirement(self):
        old = load_registry(registry_fixture())
        retired, _ = retire(old, "1-1-1")
        renamed, _ = rename(old, "1-1-1", "New", "Clarify", "2026-11-12")
        renamed, _ = retire(renamed, "1-1-1")
        with self.assertRaisesRegex(RegistryError, "retired classification cannot be renamed"):
            validate_evolution(retired, renamed)

    def test_independent_checkout_renames_cannot_replace_accepted_history(self):
        old = load_registry(registry_fixture())
        accepted, _ = rename(old, "1-1-1", "Accepted", "Accepted reason", "2026-11-12")
        other, _ = rename(old, "1-1-1", "Other", "Concurrent reason", "2026-11-12")
        validate_evolution(old, accepted)
        validate_evolution(old, other)
        with self.assertRaisesRegex(RegistryError, "modified or deleted"):
            validate_evolution(accepted, other)

    def test_atomic_rename_rejects_stale_hash_and_cleans_temporary_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / REGISTRY
            before = registry_fixture()
            path.write_bytes(before)
            transform = lambda r: rename(r, "1-1-1", "New", "Clarify", "2026-11-12")
            result = atomic_update(path, registry_hash(before), transform, load_registry)
            saved = path.read_bytes()
            self.assertEqual(result["sha256"], registry_hash(saved))
            self.assertEqual(load_registry(saved)["rename_history"][0]["new_name"], "New")
            with self.assertRaisesRegex(RegistryError, "stale"):
                atomic_update(path, registry_hash(before), transform, load_registry)
            self.assertEqual(path.read_bytes(), saved)
            self.assertEqual([p.name for p in path.parent.iterdir()], [REGISTRY])

    def test_stale_hash_and_lock_refuse_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / REGISTRY
            before = registry_fixture()
            path.write_bytes(before)
            with self.assertRaisesRegex(RegistryError, "stale"):
                atomic_update(path, "0" * 64, lambda r: allocate(r, "1-1", "Next", article_id=str(uuid.uuid4())), lambda _: None)
            self.assertEqual(path.read_bytes(), before)
            lock = path.with_name(path.name + ".lock")
            lock.write_text("synthetic owner")
            with self.assertRaisesRegex(RegistryError, "locked"):
                atomic_update(path, registry_hash(before), lambda r: allocate(r, "1-1", "Next", article_id=str(uuid.uuid4())), lambda _: None)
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
                atomic_update(path, registry_hash(before), lambda r: allocate(r, "1-1", "Next", article_id=str(uuid.uuid4())), reject)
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
                atomic_update(path, registry_hash(before), lambda r: allocate(r, "1-1", "Next", article_id=str(uuid.uuid4())), external_edit)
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
                "lambda r: allocate(r,'1-1',sys.argv[4],str(uuid.uuid4())),lambda d: None))\n"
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
            accepted, _ = allocate(old, "1-1", "Accepted allocation", article_id=str(uuid.uuid4()))
            other, _ = allocate(old, "1-1", "Other checkout", article_id=str(uuid.uuid4()))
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
            theme = run("classify-add", "--parent", "2", "--name", "Theme", "--expect", json.loads(again.stdout)["sha256"])
            self.assertEqual(theme.returncode, 0, theme.stderr)
            token = json.loads(theme.stdout)["sha256"]
            missing = run("classify-add", "--parent", "2-1", "--name", "Document", "--expect", token)
            self.assertNotEqual(missing.returncode, 0)
            document = run("classify-add", "--parent", "2-1", "--name", "Document",
                           "--article-id", ARTICLE_ID, "--expect", token)
            self.assertEqual(document.returncode, 0, document.stderr)
            self.assertEqual(json.loads(document.stdout)["code"], "2-1-1")
            (repo / "projects").mkdir()
            (repo / "projects/document.md").write_bytes(article(classification="2-1-1"))
            checked = run("check")
            self.assertEqual(checked.returncode, 0, checked.stderr)

if __name__ == "__main__":
    unittest.main()
