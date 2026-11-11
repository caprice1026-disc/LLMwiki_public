import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from provenance import REGISTRY, REPRODUCTION_STATES, SourceError, validate_sources

ARTICLE_ID = "90b7bb5b-e4b2-41dc-8ab3-c6f6919f8d4b"
SECOND_ID = "7dcff9c6-24cc-4e80-a178-13c82c7ab9f4"
ARTICLES = {
    "projects/example.md": {"id": ARTICLE_ID, "created": "2026-11-10", "updated": "2026-11-12"},
    "projects/other.md": {"id": SECOND_ID, "created": "2026-11-10", "updated": "2026-11-10"},
}


def source(**changes):
    result = {"url": "https://example.org/paper?version=1", "ref": "v1",
              "checked": "2026-11-11", "reproduction": "not-run"}
    result.update(changes)
    return result


def registry():
    return {"schema_version": 1,
            "articles": [{"article_id": ARTICLE_ID, "sources": [source()]}]}


def encoded(value):
    return json.dumps(value, ensure_ascii=False).encode("utf-8")


class SourceValidation(unittest.TestCase):
    def test_partial_registry_and_empty_registry(self):
        value = registry()
        self.assertEqual(validate_sources(encoded(value), ARTICLES), value)
        self.assertEqual(validate_sources(b'{"schema_version":1,"articles":[]}', {}),
                         {"schema_version": 1, "articles": []})
        self.assertEqual(REGISTRY, "source-registry.json")

    def test_multiple_sources_have_independent_dates_and_results(self):
        value = registry()
        value["articles"][0]["sources"] += [
            source(url="https://example.org/data", checked="2026-11-09", reproduction="reproduced"),
            source(url="http://example.net/report", checked="2026-11-12", reproduction="failed"),
        ]
        original_articles = copy.deepcopy(ARTICLES)
        result = validate_sources(encoded(value), ARTICLES)
        self.assertEqual(result, value)
        self.assertEqual(ARTICLES, original_articles)
        self.assertEqual(result["articles"][0]["sources"][0]["checked"], "2026-11-11")

    def test_move_keeps_article_id_reference(self):
        self.assertEqual(validate_sources(encoded(registry()),
                         {"research/moved.md": ARTICLES["projects/example.md"]}), registry())

    def test_dangling_article_is_rejected(self):
        with self.assertRaisesRegex(SourceError, "does not exist"):
            validate_sources(encoded(registry()), {})

    def test_duplicate_article_and_source_are_rejected(self):
        value = registry()
        value["articles"].append(copy.deepcopy(value["articles"][0]))
        with self.assertRaisesRegex(SourceError, "duplicate article_id"):
            validate_sources(encoded(value), ARTICLES)
        value = registry()
        value["articles"][0]["sources"].append(source(checked="2026-11-12"))
        with self.assertRaisesRegex(SourceError, "duplicates a source"):
            validate_sources(encoded(value), ARTICLES)

    def test_distinct_version_or_article_can_share_url(self):
        value = registry()
        value["articles"][0]["sources"].append(source(ref="v2"))
        value["articles"].append({"article_id": SECOND_ID, "sources": [source()]})
        self.assertEqual(validate_sources(encoded(value), ARTICLES), value)

    def test_duplicate_json_keys_at_each_level_are_rejected(self):
        values = [
            b'{"schema_version":1,"schema_version":1,"articles":[]}',
            ('{"schema_version":1,"articles":[{"article_id":"' + ARTICLE_ID
             + '","article_id":"' + ARTICLE_ID + '","sources":[]}]}').encode(),
            encoded(registry()).replace(b'"ref": "v1"', b'"ref": "v1", "ref": "v2"'),
        ]
        for value in values:
            with self.subTest(value=value), self.assertRaisesRegex(SourceError, "duplicate JSON key"):
                validate_sources(value, ARTICLES)

    def test_strict_field_sets(self):
        for level in ("registry", "article", "source"):
            for operation in ("missing", "unknown"):
                value = registry()
                obj = {"registry": value, "article": value["articles"][0],
                       "source": value["articles"][0]["sources"][0]}[level]
                if operation == "missing":
                    obj.pop(next(iter(obj)))
                else:
                    obj["unexpected"] = "value"
                with self.subTest(level=level, operation=operation), self.assertRaises(SourceError):
                    validate_sources(encoded(value), ARTICLES)

    def test_invalid_shapes_and_schema_version(self):
        values = [[], None, {"schema_version": True, "articles": []},
                  {"schema_version": 2, "articles": []},
                  {"schema_version": 1, "articles": {}},
                  {"schema_version": 1, "articles": [None]},
                  {"schema_version": 1, "articles": [{"article_id": ARTICLE_ID, "sources": []}]},
                  {"schema_version": 1, "articles": [{"article_id": ARTICLE_ID, "sources": [None]}]}]
        for value in values:
            with self.subTest(value=value), self.assertRaises(SourceError):
                validate_sources(encoded(value), ARTICLES)

    def test_uuid_is_canonical(self):
        for article_id in ("invalid", ARTICLE_ID.upper(), ARTICLE_ID.replace("-", ""), "", 1):
            value = registry()
            value["articles"][0]["article_id"] = article_id
            with self.subTest(article_id=article_id), self.assertRaises(SourceError):
                validate_sources(encoded(value), ARTICLES)

    def test_ref_and_date_are_explicit(self):
        for changes in ({"ref": ""}, {"ref": " "}, {"ref": "v1\nsecret"}, {"ref": None},
                        {"checked": "2026-2-03"}, {"checked": "2026-02-30"},
                        {"checked": "2026-11-11T00:00:00Z"}, {"checked": None}):
            value = registry()
            value["articles"][0]["sources"][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(SourceError):
                validate_sources(encoded(value), ARTICLES)

    def test_reproduction_enum(self):
        for state in REPRODUCTION_STATES:
            value = registry()
            value["articles"][0]["sources"][0]["reproduction"] = state
            self.assertEqual(validate_sources(encoded(value), ARTICLES), value)
        for state in ("success", "", None, []):
            value = registry()
            value["articles"][0]["sources"][0]["reproduction"] = state
            with self.subTest(state=state), self.assertRaises(SourceError):
                validate_sources(encoded(value), ARTICLES)

    def test_unsafe_urls_and_credentials_are_rejected_without_echo(self):
        urls = ["file:///private/input", "javascript:alert(1)", "//example.org/path",
                "https:///missing-host", "https://user:do-not-print@example.org/path",
                "https://example.org/?api_key=do-not-print",
                "https://example.org/?%61ccess_token=do-not-print",
                "https://example.org/#authorization=do-not-print",
                "https://example.org/?X-Amz-Signature=do-not-print",
                "https://example.org:99999/path", "https://[broken/path",
                "https://example.org/space here", "https://example.org/%0Aheader",
                "https://example.org/%zz", "https://example.org\\@other.org/path",
                "https://user%40example.org/path", "https://./path", None]
        for url in urls:
            value = registry()
            value["articles"][0]["sources"][0]["url"] = url
            with self.subTest(url=url), self.assertRaises(SourceError) as caught:
                validate_sources(encoded(value), ARTICLES)
            self.assertNotIn("do-not-print", str(caught.exception))

    def test_invalid_json_and_unicode(self):
        for value in (b'{"schema_version":1,"articles":[],}', b"\xff",
                      b'{"schema_version":NaN,"articles":[]}'):
            with self.subTest(value=value), self.assertRaises(SourceError):
                validate_sources(value, ARTICLES)
        value = registry()
        value["articles"][0]["sources"][0]["ref"] = "\ud800"
        with self.assertRaisesRegex(SourceError, "valid Unicode"):
            validate_sources(json.dumps(value).encode("utf-8"), ARTICLES)


if __name__ == "__main__":
    unittest.main()
