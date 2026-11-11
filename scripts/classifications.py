"""Hierarchical classification registry with tombstones and optimistic local locking."""
from __future__ import annotations

import copy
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
    return {"schema_version": 1, "revision": 0, "next": {"": 1}, "nodes": []}

def validate_registry(reg: dict) -> dict[str, dict]:
    if not isinstance(reg, dict) or set(reg) != {"schema_version", "revision", "next", "nodes"}:
        raise RegistryError("invalid registry fields")
    if type(reg["schema_version"]) is not int or reg["schema_version"] != 1:
        raise RegistryError("unsupported registry version")
    if type(reg["revision"]) is not int or reg["revision"] < 0:
        raise RegistryError("invalid registry revision")
    if not isinstance(reg["next"], dict) or not isinstance(reg["nodes"], list):
        raise RegistryError("invalid counters or nodes")
    by_code, ids, names = {}, set(), set()
    for node in reg["nodes"]:
        if not isinstance(node, dict) or set(node) != {"id", "code", "name", "retired"}:
            raise RegistryError("invalid classification node")
        code = node["code"]
        if not numeric_key(code):
            raise RegistryError("root is not a classification node")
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
        if not node["retired"]:
            if label in names:
                raise RegistryError("duplicate active classification name under the same parent")
            names.add(label)
        by_code[code] = node
        ids.add(node["id"])
    if reg["revision"] != len(by_code) + sum(n["retired"] for n in by_code.values()):
        raise RegistryError("revision must preserve allocation and retirement history")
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
    return by_code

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
    for code, node in old.items():
        if code not in new:
            raise RegistryError("classification history was deleted: " + code)
        other = new[code]
        if any(node[k] != other[k] for k in ("id", "code", "name")):
            raise RegistryError("classification allocation conflict against base: " + code)
        if node["retired"] and not other["retired"]:
            raise RegistryError("retired classification cannot be reused: " + code)
    for parent, counter in previous["next"].items():
        if current["next"].get(parent, 0) < counter:
            raise RegistryError("classification counter moved backwards")
    if current["revision"] < previous["revision"]:
        raise RegistryError("registry revision moved backwards")

def validate_article_classification(meta: dict, reg: dict) -> None:
    code = meta["classification"]
    if len(numeric_key(code)) != 3:
        raise RegistryError("article classification requires major-middle-minor, e.g. 1-2-12")
    node = validate_registry(reg).get(code)
    if node is None:
        raise RegistryError("article classification is not registered: " + code)
    if node["retired"] and meta["status"] != "archived":
        raise RegistryError("only archived articles may keep a retired classification")

def allocate(reg: dict, parent: str, name: str) -> tuple[dict, str]:
    nodes = validate_registry(reg)
    normalized_name(name)
    if parent:
        if len(numeric_key(parent)) >= 3 or parent not in nodes or nodes[parent]["retired"]:
            raise RegistryError("select an active root/major/middle parent")
    value = copy.deepcopy(reg)
    number = value["next"][parent]
    code = (parent + "-" if parent else "") + str(number)
    value["next"][parent] = number + 1
    value["nodes"].append({"id": str(uuid.uuid4()), "code": code, "name": name, "retired": False})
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
