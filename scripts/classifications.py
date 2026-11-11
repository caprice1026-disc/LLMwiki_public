"""Project/theme/document numbering with UUID ownership and auditable history."""
from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
import os
import re
import tempfile
import unicodedata
import uuid
from pathlib import Path

REGISTRY = "classification-registry.json"
CODE = re.compile(r"[1-9][0-9]*(?:-[1-9][0-9]*){0,2}")

class RegistryError(ValueError):
    pass

def numeric_key(code: str) -> tuple[int, ...]:
    if code == "":
        return ()
    if not isinstance(code, str) or len(code) > 32 or not CODE.fullmatch(code):
        raise RegistryError("classification code must contain 1-3 positive integers without leading zeroes")
    parts = tuple(int(p) for p in code.split("-"))
    if any(p > 2147483647 for p in parts):
        raise RegistryError("classification number exceeds supported range")
    return parts

def parent_of(code: str) -> str:
    return code.rpartition("-")[0]

def normalized_name(name: str) -> str:
    if not isinstance(name, str) or not name.strip() or name != name.strip() or len(name) > 120:
        raise RegistryError("classification name must contain 1-120 trimmed characters")
    if any(ord(c) < 32 for c in name):
        raise RegistryError("classification name must be one line")
    return unicodedata.normalize("NFC", name).casefold()

def empty_registry() -> dict:
    return {"schema_version": 3, "revision": 0, "next": {"": 1}, "nodes": [],
            "rename_history": [], "migration": None}

def validate_uuid(value: str) -> None:
    try:
        if str(uuid.UUID(value)) != value:
            raise ValueError()
    except (ValueError, TypeError, AttributeError) as exc:
        raise RegistryError("article_id must be a lowercase UUID") from exc

def require_document_registry(reg: dict) -> None:
    if reg["schema_version"] != 3:
        raise RegistryError("migrate legacy registry to schema v3 project-theme-document numbering")

def validate_rename_details(reason: str, date: str) -> None:
    if (not isinstance(reason, str) or not reason.strip() or reason != reason.strip()
            or len(reason.splitlines()) != 1 or any(ord(c) < 32 for c in reason)):
        raise RegistryError("rename reason must be nonempty trimmed text on one line")
    try:
        if not isinstance(date, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date):
            raise ValueError()
        dt.date.fromisoformat(date)
    except ValueError as exc:
        raise RegistryError("rename date must be a real YYYY-MM-DD date") from exc

def validate_registry(reg: dict) -> dict[str, dict]:
    if not isinstance(reg, dict):
        raise RegistryError("invalid registry fields")
    version = reg.get("schema_version")
    if type(version) is not int or version not in {1, 2, 3}:
        raise RegistryError("unsupported registry version")
    fields = {"schema_version", "revision", "next", "nodes"}
    if version >= 2:
        fields.add("rename_history")
    if version == 3:
        fields.add("migration")
    if set(reg) != fields:
        raise RegistryError("invalid registry fields")
    if type(reg["revision"]) is not int or reg["revision"] < 0:
        raise RegistryError("invalid registry revision")
    if not isinstance(reg["next"], dict) or not isinstance(reg["nodes"], list):
        raise RegistryError("invalid counters or nodes")
    by_code, ids, names, article_ids = {}, set(), set(), set()
    for node in reg["nodes"]:
        if not isinstance(node, dict):
            raise RegistryError("invalid classification node")
        code = node.get("code")
        depth = len(numeric_key(code))
        node_fields = {"id", "code", "name", "retired"}
        if version == 3 and depth == 3:
            node_fields.add("article_id")
        if set(node) != node_fields:
            raise RegistryError("invalid classification node fields; documents require article_id")
        if not depth:
            raise RegistryError("root is not a classification node")
        if version == 3 and depth == 3:
            validate_uuid(node["article_id"])
            if node["article_id"] in article_ids:
                raise RegistryError("article UUID already has a document number")
            article_ids.add(node["article_id"])
        try:
            if str(uuid.UUID(node["id"])) != node["id"]:
                raise ValueError()
        except (ValueError, TypeError, AttributeError) as exc:
            raise RegistryError("classification node id must be a lowercase UUID") from exc
        if code in by_code or node["id"] in ids:
            raise RegistryError("classification collision: duplicate code or node id")
        if type(node["retired"]) is not bool:
            raise RegistryError("retired must be a boolean")
        label = (parent_of(code), normalized_name(node["name"]))
        if not node["retired"] and (version < 3 or depth < 3):
            if label in names:
                raise RegistryError("duplicate active classification name under the same parent")
            names.add(label)
        by_code[code] = node
        ids.add(node["id"])
    history = reg.get("rename_history", [])
    if not isinstance(history, list):
        raise RegistryError("rename history must be a list")
    latest_names = {}
    for entry in history:
        if not isinstance(entry, dict) or set(entry) != {"code", "old_name", "new_name", "reason", "date"}:
            raise RegistryError("invalid rename history entry")
        code = entry["code"]
        if not numeric_key(code) or code not in by_code:
            raise RegistryError("rename history references a missing classification")
        normalized_name(entry["old_name"])
        normalized_name(entry["new_name"])
        validate_rename_details(entry["reason"], entry["date"])
        if entry["old_name"] == entry["new_name"]:
            raise RegistryError("rename must change the classification name")
        if code in latest_names and entry["old_name"] != latest_names[code]:
            raise RegistryError("rename history name chain is broken: " + code)
        latest_names[code] = entry["new_name"]
    if any(by_code[code]["name"] != name for code, name in latest_names.items()):
        raise RegistryError("classification name does not match rename history")
    if reg["revision"] != len(by_code) + sum(n["retired"] for n in by_code.values()) + len(history):
        raise RegistryError("revision must preserve allocation, retirement and rename history")
    parents = {""} | {c for c in by_code if len(numeric_key(c)) < 3}
    if set(reg["next"]) != parents:
        raise RegistryError("missing or unexpected sibling counter")
    for code, node in by_code.items():
        parent = parent_of(code)
        if parent and parent not in by_code:
            raise RegistryError("classification parent is missing: " + code)
        if parent and by_code[parent]["retired"] and not node["retired"]:
            raise RegistryError("active classification has a retired parent")
    for parent in parents:
        numbers = sorted(numeric_key(c)[-1] for c in by_code if parent_of(c) == parent)
        if numbers != list(range(1, len(numbers) + 1)):
            raise RegistryError("classification history has a gap; retain retired nodes")
        counter = reg["next"][parent]
        if type(counter) is not int or counter != len(numbers) + 1:
            raise RegistryError("sibling counter must retain the next unused number")
    if version == 3:
        validate_migration(reg["migration"], by_code)
    return by_code

def validate_migration(migration: dict | None, nodes: dict[str, dict]) -> None:
    if migration is None:
        return
    if not isinstance(migration, dict) or set(migration) != {"previous_registry", "articles", "reason", "date"}:
        raise RegistryError("invalid numbering migration")
    previous = migration["previous_registry"]
    if not isinstance(previous, dict) or previous.get("schema_version") not in {1, 2}:
        raise RegistryError("migration must retain the legacy v1/v2 registry")
    old = validate_registry(previous)
    validate_rename_details(migration["reason"], migration["date"])
    if not isinstance(migration["articles"], list):
        raise RegistryError("migration articles must be a list")
    seen = set()
    for entry in migration["articles"]:
        if not isinstance(entry, dict) or set(entry) != {"article_id", "old_code", "new_code"}:
            raise RegistryError("invalid numbering migration article")
        validate_uuid(entry["article_id"])
        if entry["article_id"] in seen:
            raise RegistryError("duplicate migration article UUID")
        seen.add(entry["article_id"])
        old_code, new_code = entry["old_code"], entry["new_code"]
        if len(numeric_key(old_code)) != 3 or old_code not in old:
            raise RegistryError("migration old document code is not registered")
        if len(numeric_key(new_code)) != 3 or new_code not in nodes:
            raise RegistryError("migration new document code is not registered")
        if nodes[new_code]["article_id"] != entry["article_id"]:
            raise RegistryError("migration document UUID does not match its reserved number")

def record_migration(previous: dict, current: dict, articles: list[dict], reason: str, date: str) -> dict:
    """Attach immutable legacy state and per-article mapping to a new v3 registry.

    The caller updates article frontmatter and validates the entire candidate tree
    before committing the registry and articles together.
    """
    validate_registry(previous)
    validate_registry(current)
    require_document_registry(current)
    if previous["schema_version"] not in {1, 2} or current["migration"] is not None:
        raise RegistryError("numbering migration is only allowed once from v1/v2")
    value = copy.deepcopy(current)
    value["migration"] = {"previous_registry": copy.deepcopy(previous), "articles": copy.deepcopy(articles),
                          "reason": reason, "date": date}
    validate_evolution(previous, value)
    return value

def load_registry(data: bytes) -> dict:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise RegistryError("duplicate JSON key")
            result[key] = value
        return result
    try:
        reg = json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RegistryError("registry must be UTF-8 JSON") from exc
    validate_registry(reg)
    return reg

def encode_registry(reg: dict) -> bytes:
    validate_registry(reg)
    value = copy.deepcopy(reg)
    value["nodes"].sort(key=lambda node: numeric_key(node["code"]))
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")

def registry_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def validate_evolution(previous: dict, current: dict) -> None:
    old, new = validate_registry(previous), validate_registry(current)
    if current["schema_version"] < previous["schema_version"]:
        raise RegistryError("registry schema cannot move backwards")
    if previous["schema_version"] < 3 and current["schema_version"] == 3:
        migration = current["migration"]
        if migration is None or migration["previous_registry"] != previous:
            raise RegistryError("numbering migration must retain the exact base registry")
        return
    if previous["schema_version"] == 3 and previous["migration"] != current["migration"]:
        raise RegistryError("numbering migration history was modified or deleted against base")
    old_history, new_history = previous.get("rename_history", []), current.get("rename_history", [])
    if new_history[:len(old_history)] != old_history:
        raise RegistryError("rename history was modified or deleted against base")
    appended = new_history[len(old_history):]
    for code, node in old.items():
        if code not in new:
            raise RegistryError("classification history was deleted: " + code)
        other = new[code]
        if any(node[k] != other[k] for k in ("id", "code")):
            raise RegistryError("classification allocation conflict against base: " + code)
        if node.get("article_id") != other.get("article_id"):
            raise RegistryError("document number cannot be reassigned to another article UUID: " + code)
        if node["retired"] and not other["retired"]:
            raise RegistryError("retired classification cannot be reused: " + code)
        name = node["name"]
        for entry in appended:
            if entry["code"] != code:
                continue
            if node["retired"]:
                raise RegistryError("retired classification cannot be renamed: " + code)
            if entry["old_name"] != name:
                raise RegistryError("classification rename conflict against base: " + code)
            name = entry["new_name"]
        if name != other["name"]:
            raise RegistryError("classification name changed without rename history: " + code)
    for parent, counter in previous["next"].items():
        if current["next"].get(parent, 0) < counter:
            raise RegistryError("classification counter moved backwards")
    if current["revision"] < previous["revision"]:
        raise RegistryError("registry revision moved backwards")

def validate_article_classification(meta: dict, reg: dict) -> None:
    require_document_registry(reg)
    code = meta["classification"]
    if len(numeric_key(code)) != 3:
        raise RegistryError("article classification requires project-theme-document, e.g. 1-2-12")
    node = validate_registry(reg).get(code)
    if node is None:
        raise RegistryError("article classification is not registered: " + code)
    if node["article_id"] != meta["id"]:
        raise RegistryError("document number is reserved for a different article UUID: " + code)
    if node["retired"] and meta["status"] != "archived":
        raise RegistryError("only archived articles may keep a retired classification")

def allocate(reg: dict, parent: str, name: str, article_id: str | None = None) -> tuple[dict, str]:
    nodes = validate_registry(reg)
    require_document_registry(reg)
    normalized_name(name)
    if parent:
        if len(numeric_key(parent)) >= 3 or parent not in nodes or nodes[parent]["retired"]:
            raise RegistryError("select an active root/project/theme parent")
    document = len(numeric_key(parent)) == 2
    if document:
        validate_uuid(article_id)
    elif article_id is not None:
        raise RegistryError("--article-id is only allowed when allocating a document under a theme")
    value = copy.deepcopy(reg)
    number = value["next"][parent]
    code = (parent + "-" if parent else "") + str(number)
    value["next"][parent] = number + 1
    node = {"id": str(uuid.uuid4()), "code": code, "name": name, "retired": False}
    if document:
        node["article_id"] = article_id
    value["nodes"].append(node)
    if len(numeric_key(code)) < 3:
        value["next"][code] = 1
    value["revision"] += 1
    validate_registry(value)
    return value, code

def retire(reg: dict, code: str) -> tuple[dict, str]:
    nodes = validate_registry(reg)
    if code not in nodes or nodes[code]["retired"]:
        raise RegistryError("select an active classification")
    if any(c.startswith(code + "-") and not n["retired"] for c, n in nodes.items()):
        raise RegistryError("retire active descendants first")
    value = copy.deepcopy(reg)
    next(n for n in value["nodes"] if n["code"] == code)["retired"] = True
    value["revision"] += 1
    validate_registry(value)
    return value, code

def rename(reg: dict, code: str, name: str, reason: str, date: str) -> tuple[dict, str]:
    nodes = validate_registry(reg)
    if code not in nodes or nodes[code]["retired"]:
        raise RegistryError("select an active classification")
    normalized_name(name)
    validate_rename_details(reason, date)
    if name == nodes[code]["name"]:
        raise RegistryError("rename must change the classification name")
    value = copy.deepcopy(reg)
    value["schema_version"] = max(2, reg["schema_version"])
    value.setdefault("rename_history", []).append({"code": code, "old_name": nodes[code]["name"],
                                                "new_name": name, "reason": reason, "date": date})
    next(n for n in value["nodes"] if n["code"] == code)["name"] = name
    value["revision"] += 1
    validate_registry(value)
    return value, code

def atomic_update(path: Path, expected: str, transform, review) -> dict:
    if not re.fullmatch(r"[0-9a-f]{64}", expected or ""):
        raise RegistryError("--expect requires the exact SHA-256 from classify-list")
    if path.is_symlink():
        raise RegistryError("registry must not be a symlink")
    lock = path.with_name(path.name + ".lock")
    try:
        fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise RegistryError("classification registry is locked; do not retry without inspecting its owner") from exc
    temp = None
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(str(os.getpid()) + "\n")
        before = path.read_bytes()
        if registry_hash(before) != expected:
            raise RegistryError("stale registry hash; reload classifications and retry deliberately")
        previous = load_registry(before)
        updated, code = transform(previous)
        validate_evolution(previous, updated)
        data = encode_registry(updated)
        review(data)
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".classification-", suffix=".tmp", delete=False) as f:
            temp = Path(f.name)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if path.read_bytes() != before:
            raise RegistryError("registry changed outside the lock; refusing to overwrite")
        os.replace(temp, path)
        temp = None
        return {"code": code, "revision": updated["revision"], "sha256": registry_hash(data)}
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
        lock.unlink()
