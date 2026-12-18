import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_bibliography import changed_dois


class BibliographyTests(unittest.TestCase):
    def setUp(self):
        self.doi = "10.1000/example"
        self.citation = {"title": "Original", "author": [{"family": "A"}, {"family": "B"}]}
        self.record = {"csl": self.citation, "kind": "Preprint", "fetched_at": "yesterday"}
        self.before = {"entries": {self.doi: self.record}}

    def test_refresh_only(self):
        updated = dict(self.record, fetched_at="today", source="new provider")
        after = {"entries": {self.doi: updated}, "last_success": "today",
                 "last_attempt": "today", "discovered": {self.doi: {"source": "ORCID"}}}
        self.assertEqual(changed_dois(self.before, after), [])

    def test_new_preprint_and_removed_record(self):
        empty = {"entries": {}}
        self.assertEqual(changed_dois(empty, self.before), [self.doi])
        self.assertEqual(changed_dois(self.before, empty), [self.doi])

    def test_corrections_and_publication_links(self):
        for change in ({"csl": dict(self.citation, title="Corrected")},
                       {"csl": dict(self.citation, author=self.citation["author"][::-1])},
                       {"kind": "Article"}, {"published_dois": ["10.1000/published"]}):
            with self.subTest(change=change):
                after = {"entries": {self.doi: {**self.record, **change}}}
                self.assertEqual(changed_dois(self.before, after), [self.doi])
