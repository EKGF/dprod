"""Check the figures readers actually receive in GraphArch and ReSpec."""
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from rdflib import Graph, SH, Namespace

ROOT = Path(__file__).resolve().parents[1]
STANDARDS = ROOT / 'publication/standards'


class DiagramTests(unittest.TestCase):
    def labels(self, path):
        svg = ET.parse(path).getroot()
        self.assertEqual(svg.get('role'), 'img')
        self.assertTrue(svg.findtext('{*}title'))
        self.assertTrue(svg.findtext('{*}desc'))
        self.assertIsNone(svg.find('.//{*}foreignObject'))
        return {node.text for node in svg.iterfind('.//{*}text')}

    def test_figures_are_shared_by_both_publications(self):
        template = (ROOT / 'respec/template.html').read_text()
        manifest = json.loads((ROOT / 'publication/publications.json').read_text())
        assets = next(p['assets'] for p in manifest['publications'] if p['branch'] == 'develop')
        for name, filename in [('model', 'DPROD.drawio.svg'),
                               ('contracts-model', 'dprod-contracts-overview.svg')]:
            path = 'assets/' + filename
            with self.subTest(name=name):
                self.assertIn(path, assets)
                self.assertIn(f'src="./{path}"', template)
                self.assertIn(f'](../../{path})', (STANDARDS / f'{name}.md').read_text())

    def test_model_covers_profile_properties(self):
        labels = self.labels(ROOT / 'assets/DPROD.drawio.svg')
        graph = Graph().parse(ROOT / 'ontology/dprod/dprod-shapes.ttl')
        shapes = Namespace('https://ekgf.org/dprod/spec/develop/shapes/')
        terms = {s.removesuffix(' (inverse)') for s in labels}
        for name in ('DataProduct', 'DataService', 'Dataset', 'Distribution'):
            shape = shapes[name + 'Shape']
            cls = graph.value(shape, SH.targetClass)
            self.assertIn(graph.qname(cls), labels)
            for prop in graph.objects(shape, SH.property):
                term = graph.namespace_manager.compute_qname(graph.value(prop, SH.path))[2]
                self.assertIn(term, terms)
        self.assertNotIn('conformTo', labels)

    def test_contract_terms_and_duty_states(self):
        labels = self.labels(ROOT / 'assets/dprod-contracts-overview.svg')
        required = {
            'DataOffer', 'DataContract', 'odrl:Offer', 'odrl:Agreement',
            'odrl:assigner', 'odrl:assignee', 'odrl:obligation', 'odrl:permission',
            'odrl:prohibition', 'dprod:schedule', 'dprod:acceptsOffer',
            'dprod:offerLifecycleStatus', 'dprod:contractLifecycleStatus',
            'dprod:dutyState', 'Pending', 'Active', 'Fulfilled', 'Violated',
        }
        self.assertFalse(required - labels, required - labels)

    def test_concepts_overview(self):
        labels = self.labels(ROOT / 'publication/project-site/assets/dprod-overview-model.svg')
        self.assertTrue({'Data Product', 'Data Service', 'Dataset', 'Distribution',
                         'ports', 'datasets', 'access', 'forms'} <= labels)
