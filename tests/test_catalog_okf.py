"""Exercise the checkout catalog without relying on a fixed entry count."""

from collections import Counter
from pathlib import Path

from awesome_okf.catalog import load_catalog

CATALOG = Path(__file__).resolve().parents[1] / "data" / "catalog.yaml"


def test_lookup_and_filter_by_kind():
    catalog = load_catalog(CATALOG)
    entry = catalog.by_id("myokf-cli")
    assert entry is not None
    assert entry.kind == "tool"
    assert catalog.by_id("no-such-okf-resource") is None
    assert catalog.by_kind("tool") == [item for item in catalog.entries if item.kind == "tool"]


def test_search_respects_case_filter_and_limit():
    catalog = load_catalog(CATALOG)
    assert catalog.search("MYOKF-CLI", kind="tool", limit=1) == [catalog.by_id("myokf-cli")]
    assert catalog.search("   ") == []
    hits = catalog.search("okf", limit=2)
    assert len(hits) == 2
    assert hits == catalog.search("okf")[:2]


def test_stats_match_catalog_contents():
    catalog = load_catalog(CATALOG)
    counts = catalog.stats()
    assert counts["total"] == len(catalog.entries)
    assert counts["official"] == sum(entry.official for entry in catalog.entries)
    for kind, total in Counter(entry.kind for entry in catalog.entries).items():
        assert counts[kind] == total
    for category, total in Counter(entry.category for entry in catalog.entries).items():
        assert counts[f"category:{category}"] == total
