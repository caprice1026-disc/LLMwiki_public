"""Validate an optional article-to-source registry using only the standard library.

Source checking dates and reproduction results describe evidence, independently of
an article's editing dates. This module never fetches URLs or reruns experiments.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import uuid
from urllib.parse import parse_qsl, unquote, urlsplit

REGISTRY = "source-registry.json"
REPRODUCTION_STATES = {"not-run", "reproduced", "failed", "unavailable"}
_CREDENTIAL_KEYS = {
    "accesskey", "accesskeyid", "apikey", "auth", "authorization",
    "awsaccesskeyid", "clientsecret", "credential", "credentials", "key",
    "passwd", "password", "pwd", "secret", "sig", "signature", "token",
}


class SourceError(ValueError):
    pass


def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise SourceError("duplicate JSON key in source registry")
        result[key] = value
    return result


def _invalid_constant(value: str) -> None:
    raise SourceError("nonstandard JSON constant in source registry")


def _keys(value: object, expected: set[str], where: str) -> None:
    if not isinstance(value, dict) or set(value) != expected:
        raise SourceError(where + " has missing or unknown fields")


def _string(value: object, where: str) -> str:
    if (not isinstance(value, str) or not value or value != value.strip()
            or any(ord(char) < 32 or ord(char) == 127 for char in value)):
        raise SourceError(where + " must be a nonempty string without surrounding whitespace or controls")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise SourceError(where + " must contain valid Unicode") from exc
    return value


def _credential_key(key: str) -> bool:
    normalized = re.sub(r"[^a-z0-9]", "", key.casefold())
    return (normalized in _CREDENTIAL_KEYS or "credential" in normalized
            or normalized.endswith(("token", "secret", "password", "signature", "apikey")))


def _url(value: object, where: str) -> str:
    value = _string(value, where)
    if (any(char.isspace() for char in value) or "\\" in value
            or re.search(r"%(?![0-9A-Fa-f]{2})", value)
            or any(ord(char) < 32 or ord(char) == 127 for char in unquote(value))):
        raise SourceError(where + " must be a safe HTTP(S) URL")
    try:
        parts = urlsplit(value)
        hostname = parts.hostname
        # Reading port also detects invalid or out-of-range port specifications.
        parts.port
        valid = (parts.scheme in {"http", "https"} and bool(parts.netloc)
                 and bool(hostname) and bool(hostname.strip("."))
                 and "%" not in hostname and parts.username is None
                 and parts.password is None and "@" not in parts.netloc)
    except ValueError as exc:
        raise SourceError(where + " must be a safe HTTP(S) URL") from exc
    if not valid:
        raise SourceError(where + " must be an HTTP(S) URL without user information")
    for component in (parts.query, parts.fragment):
        if any(_credential_key(key) for key, _ in parse_qsl(component, keep_blank_values=True)):
            # Do not include the supplied URL, query key, or secret in diagnostics.
            raise SourceError(where + " must not include credential parameters")
    return value


def validate_sources(data: bytes, articles: dict[str, dict]) -> dict:
    """Return the validated schema-v1 registry or raise ``SourceError``.

    ``articles`` maps repository-relative paths to already validated Frontmatter.
    The registry may cover any subset of those articles. Callers keep absence of
    the registry backward-compatible by calling this function only when present.
    """
    try:
        registry = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_object,
                              parse_constant=_invalid_constant)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise SourceError("source registry must be valid UTF-8 JSON") from exc
    _keys(registry, {"schema_version", "articles"}, "source registry")
    if type(registry["schema_version"]) is not int or registry["schema_version"] != 1:
        raise SourceError("source registry schema_version must be 1")
    if not isinstance(registry["articles"], list):
        raise SourceError("source registry articles must be a list")
    available_ids = {metadata["id"] for metadata in articles.values()}
    registered_ids = set()
    for number, article in enumerate(registry["articles"]):
        where = f"source registry articles[{number}]"
        _keys(article, {"article_id", "sources"}, where)
        article_id = _string(article["article_id"], where + ".article_id")
        try:
            if str(uuid.UUID(article_id)) != article_id:
                raise ValueError()
        except ValueError as exc:
            raise SourceError(where + ".article_id must be a canonical lowercase UUID") from exc
        if article_id not in available_ids:
            raise SourceError(where + " refers to an article that does not exist")
        if article_id in registered_ids:
            raise SourceError(where + " has a duplicate article_id")
        registered_ids.add(article_id)
        if not isinstance(article["sources"], list) or not article["sources"]:
            raise SourceError(where + ".sources must be a nonempty list")
        seen_sources = set()
        for source_number, source in enumerate(article["sources"]):
            source_where = f"{where}.sources[{source_number}]"
            _keys(source, {"url", "ref", "checked", "reproduction"}, source_where)
            url = _url(source["url"], source_where + ".url")
            ref = _string(source["ref"], source_where + ".ref")
            checked = _string(source["checked"], source_where + ".checked")
            try:
                if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", checked):
                    raise ValueError()
                dt.date.fromisoformat(checked)
            except ValueError as exc:
                raise SourceError(source_where + ".checked must be a valid YYYY-MM-DD date") from exc
            if (not isinstance(source["reproduction"], str)
                    or source["reproduction"] not in REPRODUCTION_STATES):
                raise SourceError(source_where + ".reproduction is invalid")
            if (url, ref) in seen_sources:
                raise SourceError(source_where + " duplicates a source URL and ref")
            seen_sources.add((url, ref))
    return registry
