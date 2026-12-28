"""The published JSON-LD contexts match the ontology, and the released ones never change."""
import hashlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from jsonld_contexts import PublishedContexts


class PublishedContextTests(unittest.TestCase):
    def test_contexts_match_the_ontology(self):
        self.assertEqual(PublishedContexts().outdated(), [], 'run python scripts/jsonld_contexts.py')

    def test_contexts_of_the_release_are_frozen(self):
        for name, digest in {
            'dprod-context': '5235c9194e97764bb5867e881232df685d6b0c469e625b636ad489e2bb02cea4',
            'dprod-simple': '86a1ef60a0d2c5bfc30599c57a5bfdb874717ed056b1e0c7923c800daaab17ee',
        }.items():
            path = ROOT / f'publication/contexts/1.0/{name}.jsonld'
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest, name)


if __name__ == '__main__':
    unittest.main()
