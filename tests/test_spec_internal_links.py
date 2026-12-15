"""Every in-page link in the generated specification must reach an element.

Property identifiers in the contracts sections used to link to ``#<local
name>`` while their headings were ``<class>-<property>``, and the prose
linked ``#dataproduct`` while the class heading was ``dataproductshape``.
ReSpec does not report a dangling fragment, so the links failed silently.

The check reads ``dist/index.html``, which ``python spec-generator/main.py``
writes. The generator fetches DCAT remotely, so the test skips when the page
has not been built rather than building it itself.
"""

from __future__ import annotations

import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
GENERATED_SPEC = REPOSITORY_ROOT / "dist" / "index.html"


class _AnchorCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.fragments: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.add(attributes["id"])
        if tag == "a" and attributes.get("name"):
            self.ids.add(attributes["name"])
        href = attributes.get("href")
        if href and href.startswith("#") and len(href) > 1:
            self.fragments.append(href[1:])


class SpecInternalLinksTest(unittest.TestCase):
    def test_ci_builds_the_spec_before_link_checks(self) -> None:
        workflow = (REPOSITORY_ROOT / ".github/workflows/build-spec.yml").read_text()
        self.assertLess(workflow.index("run: python spec-generator/main.py"),
                        workflow.index("run: python -m unittest discover -s tests"))

    def test_every_internal_href_resolves_to_an_id(self) -> None:
        if not GENERATED_SPEC.is_file():
            self.skipTest("dist/index.html not built; run python spec-generator/main.py")
        collector = _AnchorCollector()
        collector.feed(GENERATED_SPEC.read_text(encoding="utf-8"))
        dangling = Counter(f for f in collector.fragments if f not in collector.ids)
        self.assertEqual({}, dict(dangling), "internal links without a target id")

    def test_ids_are_unique(self) -> None:
        if not GENERATED_SPEC.is_file():
            self.skipTest("dist/index.html not built; run python spec-generator/main.py")

        class _IdCounter(HTMLParser):
            def __init__(self) -> None:
                super().__init__()
                self.ids: Counter = Counter()

            def handle_starttag(self, tag, attrs) -> None:
                value = dict(attrs).get("id")
                if value:
                    self.ids[value] += 1

        counter = _IdCounter()
        counter.feed(GENERATED_SPEC.read_text(encoding="utf-8"))
        duplicates = {k: v for k, v in counter.ids.items() if v > 1}
        self.assertEqual({}, duplicates, "ids used more than once")
