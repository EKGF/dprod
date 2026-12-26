"""Write the JSON-LD contexts of this branch to publication/contexts/.

GraphArch publishes them unchanged. `--check` writes nothing and fails when
they no longer match the ontology.
"""
import argparse
import json
from pathlib import Path
import sys

from rdflib import Graph, Namespace, OWL, RDF, URIRef
from rdflib.namespace import ODRL2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'spec-generator'))
from jsonld_context import ApplicationContext, SimpleContext

GA = Namespace('https://ekgf.org/ontology/grapharch#')
PROJECT = URIRef('urn:dprod-showcase:project')
CORE = 'ontology/dprod/dprod-ontology.ttl'


class PublishedContexts:
    """The contexts for the ontology that the published definitions collect."""

    folder = ROOT / 'publication/contexts'
    factories = {'dprod-context': ApplicationContext, 'dprod-simple': SimpleContext}

    def __init__(self):
        definitions = Graph().parse(ROOT / 'publication/definitions/develop.ttl')
        self.ontology = Graph()
        for collector in definitions.objects(PROJECT, GA.collector):
            path = str(definitions.value(collector, GA.sourcePath))
            if (definitions.value(collector, GA.collectorType) == GA.RdfFileCollector
                    and path.endswith('.ttl') and not path.endswith('-shapes.ttl')):
                self.ontology.parse(ROOT / path)
        self.namespace = str(Graph().parse(ROOT / CORE).value(
            predicate=RDF.type, object=OWL.Ontology, any=False))

    def documents(self):
        """The text of each file, by its path."""
        return {self.folder / f'{name}.jsonld': json.dumps(
                    factory(self.ontology, namespace=self.namespace).as_document(), indent=2) + '\n'
                for name, factory in self.factories.items()}

    def outdated(self):
        return [path for path, text in self.documents().items()
                if not path.is_file() or path.read_text(encoding='utf-8') != text]

    def write(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        for path, text in self.documents().items():
            path.write_text(text, encoding='utf-8')


if __name__ == '__main__':
    if not ODRL2.__annotations__:
        # Without them the plain ODRL names would silently leave the contexts.
        sys.exit('rdflib does not list the ODRL terms with this Python version; use Python 3.13')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail when a file is outdated')
    if parser.parse_args().check:
        outdated = PublishedContexts().outdated()
        if outdated:
            sys.exit('Run scripts/jsonld_contexts.py; outdated: ' + ', '.join(p.name for p in outdated))
    else:
        PublishedContexts().write()
