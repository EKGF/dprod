"""The working draft and its tests use the same publication inputs."""
from pathlib import Path
import unittest

from rdflib import Graph, Namespace

ROOT = Path(__file__).resolve().parents[1]
GA = Namespace('https://ekgf.org/ontology/grapharch#')
DOC = Namespace('urn:dprod-showcase:')


class PublicationSourceTests(unittest.TestCase):
    def test_working_draft_uses_a_standalone_legal_notice(self):
        graph = Graph().parse(ROOT / 'publication/definitions/develop.ttl')
        collector = DOC['source:legal-preamble']
        self.assertEqual(graph.value(collector, GA.collectorType), GA.HtmlPreambleCollector)
        for field in (GA.source, GA.sourcePath):
            self.assertEqual(str(graph.value(collector, field)), 'publication/standards/legal.html')
        notice = (ROOT / 'publication/standards/legal.html').read_text()
        self.assertEqual(notice.count('<details'), 1)
        self.assertIn('preamble-section', notice)
        self.assertIn('<summary>Preamble</summary>', notice)
        self.assertIn('USE OF SPECIFICATION', notice)
        self.assertNotIn('<script', notice)
        for target in (DOC.specification, DOC.pdf, DOC['omg-pdf']):
            self.assertIn((target, GA.notice, DOC['legal-notice']), graph)
            self.assertEqual(graph.value(DOC['legal-notice'], GA.fragment),
                             graph.value(collector, GA.fragment))

    def test_source_validation_is_independent_of_the_html_build(self):
        workflow = (ROOT / '.github/workflows/build-spec.yml').read_text()
        self.assertIn('name: spec-build', workflow)
        for suite in ('tests', 'dprod-contracts/tests', 'publication/tests'):
            self.assertIn(f'python -m unittest discover -s {suite}', workflow)
        self.assertIn('python dprod-contracts/validate.py', workflow)
        for retired in ('spec-generator', 'build.sh', 'dist/index.html'):
            self.assertNotIn(retired, workflow)

    def test_only_grapharch_builds_the_site(self):
        for retired in ('respec/template.html', 'spec-generator/main.py', 'archive/spec-1.0/index.html',
                        'assets/hljs-rdf.js', 'build.sh'):
            with self.subTest(path=retired):
                self.assertFalse((ROOT / retired).exists())
        for workflow in ('grapharch', 'grapharch-publication-build'):
            text = (ROOT / f'.github/workflows/{workflow}.yml').read_text()
            self.assertLess(text.index('python scripts/central_publications.py'),
                            text.index('python tests/check_publication.py'))
