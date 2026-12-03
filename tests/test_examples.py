"""Validation of the JSON-LD examples shipped in ``examples/``.

Nothing in the build used to parse the examples, so they drifted: two files were
not valid JSON at all, and none of them expanded into the graph they were meant
to denote (issues #92, #93, #119, #246, #247). This module is the regression
test asked for in #92.

Three properties are checked for every example, including the JSON-LD blocks
embedded in the example ``README.md`` files, which are what the specification
actually renders, and a fourth for the data contract examples:

1. it parses as JSON;
2. expanding it against the generated DPROD contexts drops no term — an
   undefined term must be a build failure rather than a silent omission, which
   is the whole reason neither published context carries an ``@vocab``;
3. expansion produces triples, and IRI-valued properties produce resources
   rather than literals;
4. a data contract example conforms to ``dprod-contracts-shapes.ttl``, as the
   specification says it does. ``dprod-contracts/validate.py`` checks only the
   Turtle examples next to the profile.
"""

from __future__ import annotations

import html
import json
import re
import sys
import unittest
from pathlib import Path
from typing import Iterator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "spec-generator"))

from pyld import jsonld  # noqa: E402
from pyshacl import validate  # noqa: E402
from rdflib import Graph, Literal, Namespace, OWL, RDF, SKOS, URIRef  # noqa: E402

from jsonld_context import ApplicationContext, SimpleContext  # noqa: E402

CONTEXT_IRI = "https://ekgf.org/dprod/spec/develop/dprod-context.jsonld"
SIMPLE_CONTEXT_IRI = "https://ekgf.org/dprod/spec/develop/dprod-simple.jsonld"
EXAMPLES_DIR = REPOSITORY_ROOT / "examples"
SPEC_TEMPLATE = REPOSITORY_ROOT / "respec" / "template.html"
CONTRACTS_DIR = REPOSITORY_ROOT / "dprod-contracts"
CONTRACT_EXAMPLE_PREFIXES = ("examples/contracts/", "respec/template.html#eg-contract")
JSON_BLOCK = re.compile(r"```(?:json|jsonld|json-ld)\n(.*?)```", re.DOTALL)
TURTLE_BLOCK = re.compile(r"```turtle\n(.*?)```", re.DOTALL)
SPEC_JSON_BLOCK = re.compile(
    r'<pre id="(?P<id>[^"]+)"[^>]*class="[^"]*\bjson\b[^"]*"[^>]*>(?P<body>.*?)</pre>',
    re.DOTALL,
)

#: Terms an example may legitimately leave unexpanded. Keep empty unless there
#: is a real reason: every entry is a term that silently produces no triples.
ALLOWED_DROPPED_TERMS: frozenset[str] = frozenset()


def ontology_graph() -> Graph:
    graph = Graph()
    graph.parse(REPOSITORY_ROOT / "ontology/dprod/dprod-ontology.ttl", format="ttl")
    graph.parse(REPOSITORY_ROOT / "dprod-contracts/dprod-contracts.ttl", format="ttl")
    return graph


def build_context_document() -> dict:
    """The prefixed context as the generator would publish it."""
    return ApplicationContext(ontology_graph()).as_document()


def build_simple_context_document() -> dict:
    """The simple, bare-term context as the generator would publish it."""
    return SimpleContext(ontology_graph()).as_document()


class LocalDocumentLoader:
    """Resolves the DPROD context locally and refuses every other network call.

    Tests must not depend on the context being deployed (it is not yet — see
    #232), and must not silently pass because a remote fetch failed.
    """

    def __init__(self, context_documents: dict[str, dict]) -> None:
        self._context_documents = context_documents

    def __call__(self, url: str, options: dict | None = None) -> dict:
        if url not in self._context_documents:
            raise AssertionError(
                f"Example tried to load a remote context {url!r}. Examples must "
                f"only reference the DPROD contexts plus inline contexts."
            )
        return {
            "contentType": "application/ld+json",
            "contextUrl": None,
            "documentUrl": url,
            "document": self._context_documents[url],
        }


def iter_example_documents() -> Iterator[tuple[str, object]]:
    """Every JSON-LD document in ``examples/``, standalone files and README blocks."""
    for path in sorted(EXAMPLES_DIR.rglob("*.json")) + sorted(
        EXAMPLES_DIR.rglob("*.jsonld")
    ):
        yield path.relative_to(REPOSITORY_ROOT).as_posix(), path

    for readme in sorted(EXAMPLES_DIR.rglob("README.md")):
        text = readme.read_text(encoding="utf-8")
        for match in JSON_BLOCK.finditer(text):
            line = text[: match.start()].count("\n") + 2
            name = f"{readme.relative_to(REPOSITORY_ROOT).as_posix()}:{line}"
            yield name, match.group(1)

    # The spec's own worked examples. These are the most visible documents DPROD
    # publishes, and were subject to exactly the same defects (issue #246).
    spec = SPEC_TEMPLATE.read_text(encoding="utf-8")
    for match in SPEC_JSON_BLOCK.finditer(spec):
        body = html.unescape(match.group("body"))
        if '"@context"' not in body:
            continue
        yield f"respec/template.html#{match.group('id')}", body


def unalias(node: object, aliases: dict[str, str]) -> object:
    """The document with keyword aliases (``id``, ``type``) spelt as keywords."""
    if isinstance(node, dict):
        return {
            (key if key == "@context" else aliases.get(key, key)): (
                value if key == "@context" else unalias(value, aliases)
            )
            for key, value in node.items()
        }
    if isinstance(node, list):
        return [unalias(item, aliases) for item in node]
    return node


def collect_terms(node: object, found: set[str]) -> None:
    """Every key and ``@type`` value in a document, ignoring JSON-LD keywords."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "@context":
                continue
            if not key.startswith("@"):
                found.add(key)
            if key == "@type":
                for type_name in [value] if isinstance(value, str) else value:
                    if isinstance(type_name, str):
                        found.add(type_name)
            collect_terms(value, found)
    elif isinstance(node, list):
        for item in node:
            collect_terms(item, found)


def collect_inline_prefixes(node: object, prefixes: dict[str, str]) -> None:
    """Prefixes an example declares itself, e.g. an ``ex:`` extension namespace."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "@context":
                for entry in [value] if not isinstance(value, list) else value:
                    if isinstance(entry, dict):
                        for name, iri in entry.items():
                            if isinstance(iri, str) and not name.startswith("@"):
                                prefixes[name] = iri
            else:
                collect_inline_prefixes(value, prefixes)
    elif isinstance(node, list):
        for item in node:
            collect_inline_prefixes(item, prefixes)


def resolve_term(
    term: str, prefixes: dict[str, str], bare_terms: dict[str, str] | None = None
) -> str | None:
    """Expand a term or compact IRI, or return ``None`` when nothing defines it.

    A bare term resolves only if the simple context defines it. Anything else
    resolves to nothing, which is the point: with no ``@vocab`` it cannot
    expand, and the caller reports it as dropped.
    """
    if term.startswith("http://") or term.startswith("https://"):
        return term
    if bare_terms and term in bare_terms:
        return resolve_term(bare_terms[term], prefixes)
    prefix, separator, local = term.partition(":")
    if not separator or prefix not in prefixes:
        return None
    return prefixes[prefix] + local


def iter_turtle_blocks() -> Iterator[tuple[str, str]]:
    """Turtle snippets embedded in the example ``README.md`` files."""
    for readme in sorted(EXAMPLES_DIR.rglob("README.md")):
        text = readme.read_text(encoding="utf-8")
        for match in TURTLE_BLOCK.finditer(text):
            line = text[: match.start()].count("\n") + 2
            name = f"{readme.relative_to(REPOSITORY_ROOT).as_posix()}:{line}"
            yield name, match.group(1)


class ExampleValidationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.context_document = build_context_document()
        cls.simple_context_document = build_simple_context_document()
        cls.loader = LocalDocumentLoader(
            {
                CONTEXT_IRI: cls.context_document,
                SIMPLE_CONTEXT_IRI: cls.simple_context_document,
            }
        )
        simple = cls.simple_context_document["@context"]
        cls.aliases = {
            name: value
            for name, value in simple.items()
            if isinstance(value, str) and value.startswith("@")
        }
        cls.bare_terms = {
            name: (value["@id"] if isinstance(value, dict) else value)
            for name, value in simple.items()
            if ":" not in name
            and not name.startswith("@")
            and name not in cls.aliases
            and (isinstance(value, dict) or ":" in value)
            and not (isinstance(value, str) and value.startswith("http"))
        }
        cls.documents = list(iter_example_documents())
        cls.prefixes = {
            name: iri
            for name, iri in cls.context_document["@context"].items()
            if isinstance(iri, str) and not name.startswith("@")
        }

    def parse(self, source: object) -> object:
        if isinstance(source, Path):
            return json.loads(source.read_text(encoding="utf-8"))
        return json.loads(source)

    def test_embedded_turtle_snippets_parse(self) -> None:
        """A Turtle snippet must be self-contained, prefixes included."""
        for name, snippet in iter_turtle_blocks():
            with self.subTest(example=name):
                try:
                    Graph().parse(data=snippet, format="turtle")
                except Exception as error:  # rdflib raises several types here
                    self.fail(f"{name} is not valid Turtle: {error}")

    def graph_for(self, source: object) -> Graph:
        """The RDF graph an example denotes, expanded against the DPROD context."""
        nquads = jsonld.to_rdf(
            self.parse(source),
            {
                "documentLoader": self.loader,
                "format": "application/n-quads",
                "base": "",
            },
        )
        graph = Graph()
        graph.parse(data=nquads, format="nquads")
        return graph

    def test_examples_were_found(self) -> None:
        self.assertGreater(
            len(self.documents), 5, "Example discovery found suspiciously little."
        )

    def test_every_example_is_valid_json(self) -> None:
        for name, source in self.documents:
            with self.subTest(example=name):
                try:
                    self.parse(source)
                except json.JSONDecodeError as error:
                    self.fail(f"{name} is not valid JSON: {error}")

    def test_every_example_expands_without_dropping_terms(self) -> None:
        for name, source in self.documents:
            with self.subTest(example=name):
                document = self.parse(source)

                declared: set[str] = set()
                document_unaliased = unalias(document, self.aliases)
                collect_terms(document_unaliased, declared)

                prefixes = dict(self.prefixes)
                collect_inline_prefixes(document, prefixes)

                expanded = jsonld.expand(
                    document, {"documentLoader": self.loader, "base": ""}
                )
                surviving: set[str] = set()
                collect_terms(expanded, surviving)

                dropped = sorted(
                    term
                    for term in declared
                    if term not in ALLOWED_DROPPED_TERMS
                    and (
                        (resolved := resolve_term(term, prefixes, self.bare_terms))
                        is None
                        or resolved not in surviving
                    )
                )
                self.assertEqual(
                    [],
                    dropped,
                    f"{name}: terms dropped during expansion because nothing "
                    f"defines them: {dropped}",
                )

    def test_every_example_produces_triples(self) -> None:
        for name, source in self.documents:
            with self.subTest(example=name):
                graph = self.graph_for(source)
                self.assertGreater(
                    len(graph), 0, f"{name} produced no triples at all."
                )

    def test_contract_examples_conform_to_the_contracts_shapes(self) -> None:
        """Validated as ``dprod-contracts/validate.py`` validates the Turtle examples."""
        shapes = Graph().parse(CONTRACTS_DIR / "dprod-contracts-shapes.ttl", format="ttl")
        vocabulary = Graph().parse(CONTRACTS_DIR / "dprod-contracts.ttl", format="ttl")
        contract_examples = [
            (name, source)
            for name, source in self.documents
            if name.startswith(CONTRACT_EXAMPLE_PREFIXES)
        ]
        self.assertGreater(len(contract_examples), 5)

        for name, source in contract_examples:
            with self.subTest(example=name):
                conforms, _, report = validate(
                    self.graph_for(source),
                    shacl_graph=shapes,
                    ont_graph=vocabulary,
                    inference="rdfs",
                    advanced=True,
                )
                self.assertTrue(conforms, f"{name} does not conform:\n{report}")

    def test_market_data_examples_agree_when_combined(self) -> None:
        """The published excerpts and full examples describe the same RDF resources."""
        model = (REPOSITORY_ROOT / "publication/standards/contracts-model.md").read_text()
        (excerpt,) = re.findall(r"```json example\n(.*?)```", model, re.DOTALL)
        standalone = EXAMPLES_DIR / "contracts/data-offer-and-contract/example.jsonld"
        combined = Graph().parse(CONTRACTS_DIR / "examples/baseline.ttl")
        for source in (standalone, dict(self.documents)["respec/template.html#eg-contract"], excerpt):
            combined += self.graph_for(source)
        conforms, _, report = validate(
            combined, shacl_graph=Graph().parse(CONTRACTS_DIR / "dprod-contracts-shapes.ttl"),
            ont_graph=ontology_graph(), inference="rdfs", advanced=True,
        )
        self.assertTrue(conforms, report)

    def test_customer_delivery_can_be_engaged_by_a_read_request(self) -> None:
        """Eval §7.2 selects duties only from policies granting the request."""
        ex = Namespace("https://example.org/")
        odrl = Namespace("http://www.w3.org/ns/odrl/2/")
        graphs = {
            "Turtle": Graph().parse(CONTRACTS_DIR / "examples/baseline.ttl"),
            "JSON-LD": self.graph_for(EXAMPLES_DIR / "contracts/lifecycle-and-versioning/example.jsonld"),
        }
        for name, graph in graphs.items():
            for policy in (ex.customerApiV2, ex.analyticsCustomerData2026):
                with self.subTest(source=name, policy=policy):
                    self.assertIn((policy, odrl.target, ex.customerData), graph)
                    self.assertTrue(any(
                        (rule, odrl.action, odrl.read) in graph
                        and not list(graph.objects(rule, odrl.constraint))
                        and not list(graph.objects(rule, odrl.target))
                        and (policy == ex.customerApiV2 or (rule, odrl.assignee, ex.analyticsTeam) in graph)
                        for rule in graph.objects(policy, odrl.permission)
                    ), "missing unconditional read permission on customer data")

    def test_ontology_object_properties_are_all_coerced(self) -> None:
        """Every ``owl:ObjectProperty`` must carry ``"@type": "@id"``.

        Checked against the ontology rather than against the context, so a
        property that stops being coerced is caught even though the context is
        what generated the list.
        """
        graph = Graph()
        graph.parse(
            REPOSITORY_ROOT / "ontology/dprod/dprod-ontology.ttl", format="ttl"
        )
        graph.parse(
            REPOSITORY_ROOT / "dprod-contracts/dprod-contracts.ttl", format="ttl"
        )
        context = self.context_document["@context"]

        # Queried here rather than via ApplicationContext, so that a change to
        # the generator's own derivation cannot make this test vacuous.
        namespace = self.context_document["@context"]["dprod"]
        object_properties = sorted(
            f"dprod:{str(subject)[len(namespace):]}"
            for subject in graph.subjects(RDF.type, OWL.ObjectProperty)
            if str(subject).startswith(namespace)
        )
        self.assertGreater(len(object_properties), 10)

        for term in object_properties:
            with self.subTest(term=term):
                self.assertIsInstance(
                    context.get(term),
                    dict,
                    f"{term} is an owl:ObjectProperty but the published context "
                    f"does not coerce it, so its values expand to literals.",
                )
                self.assertEqual("@id", context[term]["@type"])

    def test_no_example_yields_an_iri_shaped_literal(self) -> None:
        """A literal whose lexical form is an absolute IRI means a missed coercion.

        This is deliberately independent of the coercion list: it catches an
        IRI-valued property nobody remembered to declare, in DPROD's vocabulary
        or in any other, which is exactly how #246 went unnoticed.
        """
        iri_shaped = re.compile(r"^https?://\S+$")

        for name, source in self.documents:
            with self.subTest(example=name):
                for _, predicate, obj in self.graph_for(source):
                    if isinstance(obj, Literal) and iri_shaped.match(str(obj)):
                        self.fail(
                            f"{name}: <{predicate}> has the literal value "
                            f"{str(obj)!r}, which is an IRI. The property needs "
                            f'\'"@type": "@id"\' in the published context.'
                        )

    def test_every_example_uses_the_simple_context(self) -> None:
        """The examples are written in plain terms, so they all reference it."""
        for name, source in self.documents:
            with self.subTest(example=name):
                context = self.parse(source)["@context"]
                entries = context if isinstance(context, list) else [context]
                self.assertIn(SIMPLE_CONTEXT_IRI, entries)

    def test_simple_context_agrees_with_prefixed_context(self) -> None:
        """A bare term means exactly what its prefixed form means.

        Same IRI, and the same value coercion, except that terms whose values
        name vocabulary terms (``action``, ``operator``, statuses) use
        ``@vocab`` so that ``"action": "display"`` works.
        """
        prefixed = self.context_document["@context"]
        simple = self.simple_context_document["@context"]
        self.assertNotIn("@vocab", prefixed)
        self.assertNotIn("@vocab", simple)
        for name, prefixed_name in self.bare_terms.items():
            with self.subTest(term=name):
                definition = simple[name]
                expected = prefixed.get(prefixed_name)
                if isinstance(definition, dict) and definition.get("@type") == "@vocab":
                    self.assertIsInstance(expected, dict)
                    self.assertEqual("@id", expected["@type"])
                elif isinstance(expected, dict):
                    self.assertEqual(expected, definition)
                else:
                    self.assertEqual(prefixed_name, definition)

    def test_vocabulary_valued_terms_take_plain_names(self) -> None:
        document = {
            "@context": SIMPLE_CONTEXT_IRI,
            "id": "https://example.org/p",
            "type": "DataOffer",
            "offerLifecycleStatus": "Published",
            "permission": {"type": "Permission", "action": "display"},
        }
        triples = {
            (str(p), str(o)) for _, p, o in self.graph_for(json.dumps(document))
        }
        odrl = "http://www.w3.org/ns/odrl/2/"
        dprod = self.context_document["@context"]["dprod"]
        self.assertIn((odrl + "action", odrl + "display"), triples)
        self.assertIn((dprod + "offerLifecycleStatus", dprod + "Published"), triples)

    def test_every_data_product_lifecycle_status_is_a_concept_of_the_dprod_scheme(self) -> None:
        """Examples used to point dataProductLifecycleStatus at
        ``.../data/lifecycle-status/Consume``, an IRI nothing defines."""
        dprod = "https://ekgf.org/dprod/spec/develop/"
        ontology = Graph().parse(REPOSITORY_ROOT / "ontology/dprod/dprod-ontology.ttl", format="ttl")
        scheme = URIRef(dprod + "DataProductLifecycleStatus")
        concepts = set(ontology.subjects(SKOS.inScheme, scheme))
        self.assertEqual(
            {URIRef(dprod + n) for n in ("Ideation", "Design", "Build", "Deploy", "Consume", "Retire")},
            concepts,
        )
        for concept in concepts:
            self.assertIn((concept, RDF.type, SKOS.Concept), ontology)
            self.assertIn((concept, SKOS.topConceptOf, scheme), ontology)
        status = URIRef(dprod + "dataProductLifecycleStatus")
        seen = 0
        for name, source in self.documents:
            for value in self.graph_for(source).objects(None, status):
                seen += 1
                with self.subTest(example=name, value=str(value)):
                    self.assertIn(value, concepts)
        self.assertGreater(seen, 0, "no example states a data product lifecycle status")

    def test_a_misspelt_plain_term_is_reported(self) -> None:
        """Guards the dropped-term check itself against going vacuous."""
        document = {
            "@context": SIMPLE_CONTEXT_IRI,
            "id": "https://example.org/p",
            "type": "DataProduct",
            "outputProt": "https://example.org/port",
        }
        expanded = jsonld.expand(document, {"documentLoader": self.loader, "base": ""})
        surviving: set[str] = set()
        collect_terms(expanded, surviving)
        self.assertIsNone(resolve_term("outputProt", self.prefixes, self.bare_terms))
        self.assertNotIn("outputProt", json.dumps(expanded))


if __name__ == "__main__":
    unittest.main()
