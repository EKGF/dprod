"""Content for the Data Contracts sections of the generated specification.

The contracts SHACL file (``dprod-contracts/dprod-contracts-shapes.ttl``)
mixes three kinds of NodeShape:

* shapes that define DPROD's own contract classes (``DataOffer``,
  ``DataContract``, ``EvaluationContext``);
* shapes that constrain ODRL classes DPROD reuses (``odrl:Permission``,
  ``odrl:Duty``, ``odrl:Set`` ...) -- these are profile constraints, not
  DPROD vocabulary, and would only duplicate the ODRL specification if
  rendered as class definitions;
* ``Reject*`` shapes that forbid ODRL constructs the profile does not
  support.

Before issue #258 all of these fell through into the core "Data Product
Model" class loop, so the spec listed ``Policy``, ``Set`` and ``Offer`` as if
they were DPROD classes. The functions here split them so that the template
can render each kind in the right place.
"""

from __future__ import annotations

from dataclasses import dataclass

import html

from rdflib import Graph, Literal, Namespace, RDF, RDFS, DCTERMS, SKOS, URIRef
from rdflib.collection import Collection
from rdflib.namespace import ODRL2

from globals import ontology_namespace_iri, contracts_shapes_ns_iri
from functions import null_html_string, short_name

DPROD_NS = Namespace(ontology_namespace_iri)


def is_contracts_shape(shape_iri) -> bool:
    return str(shape_iri).startswith(contracts_shapes_ns_iri)


def is_dprod_term(iri) -> bool:
    return str(iri).startswith(ontology_namespace_iri)


def is_rejection_shape(shape_iri) -> bool:
    local_name = short_name(str(shape_iri))
    return local_name.startswith("Reject") and local_name.endswith("Shape")


def split_node_shapes(node_shapes: dict) -> tuple[list, list]:
    """Partition discovered NodeShapes into core classes and contract classes.

    Returns ``(core, contracts)``. A contracts NodeShape only counts as a
    contract *class* when its target is a DPROD term; ODRL-targeted shapes
    are excluded from both lists.
    """
    core = []
    contracts = []
    for node_shape in node_shapes.values():
        if not is_contracts_shape(node_shape.shape_iri):
            core.append(node_shape)
        elif is_dprod_term(node_shape.axiom_iri) and not is_rejection_shape(node_shape.shape_iri):
            contracts.append(node_shape)
    return core, contracts


@dataclass
class ExtensionProperty:
    """A DPROD property whose domain is an ODRL class."""
    iri: str
    name: str
    label: str | None
    description: str | None
    comment: str | None
    domain: str
    domain_iri: str
    range: str | None
    range_iri: str | None

    def html_id(self) -> str:
        return self.iri.replace(ontology_namespace_iri, "").lower()


def contract_extension_properties(g: Graph) -> list[ExtensionProperty]:
    """DPROD properties that extend ODRL classes, ordered by domain then name."""
    nm = g.namespace_manager
    found = []
    for prop in set(g.subjects(RDFS.domain, None)):
        if not is_dprod_term(prop):
            continue
        for domain in g.objects(prop, RDFS.domain):
            if not str(domain).startswith(str(ODRL2)):
                continue
            rng = g.value(prop, RDFS.range)
            found.append(ExtensionProperty(
                iri=str(prop),
                name=nm.normalizeUri(prop),
                label=null_html_string(g.value(prop, RDFS.label)),
                description=null_html_string(g.value(prop, DCTERMS.description)),
                comment=null_html_string(g.value(prop, RDFS.comment)),
                domain=nm.normalizeUri(domain),
                domain_iri=str(domain),
                range=nm.normalizeUri(rng) if rng is not None else None,
                range_iri=str(rng) if rng is not None else None,
            ))
    return sorted(found, key=lambda p: (p.domain, p.name))


@dataclass
class VocabularyTerm:
    """A contracts vocabulary term that no class or ODRL-extension section
    defines: a property without a domain, a closed class, a named individual
    or a concept scheme with its concepts."""
    iri: str
    name: str
    anchor: str
    types: list[tuple[str, str]]
    label: str | None
    description: str | None
    comment: str | None
    range: tuple[str, str] | None = None
    members: list[tuple[str, str, str]] | None = None
    scheme: tuple[str, str] | None = None
    facts: list[tuple[str, str]] | None = None


@dataclass
class VocabularyGroup:
    title: str
    anchor: str
    intro: str
    terms: list[VocabularyTerm]


_OWL = Namespace("http://www.w3.org/2002/07/owl#")
_ODRL = Namespace(str(ODRL2))


def _text(g: Graph, subject, *predicates) -> str | None:
    for predicate in predicates:
        for value in g.objects(subject, predicate):
            if isinstance(value, Literal) and value.language not in (None, "en"):
                continue
            return null_html_string(value)
    return None


def _ref(g: Graph, iri, anchors: dict) -> tuple[str, str]:
    """(href, display name) for a term: in-page when DPROD renders it."""
    key = str(iri)
    href = f"#{anchors[key]}" if key in anchors else key
    shown = g.namespace_manager.normalizeUri(iri)
    if shown.startswith("<"):
        shown = key
    return href, html.escape(shown)


def contract_vocabulary_groups(
    g: Graph,
    contracts_vocabulary: Graph,
    rendered: dict,
    taken_ids: set,
    *,
    id_prefix: str = "contract-vocabulary",
    scheme_intro: str = "Optional SKOS concept schemes shipped with the profile.",
) -> list[VocabularyGroup]:
    """Group the contracts vocabulary terms that the class and
    ODRL-extension sections do not define, so that every term the
    contracts ontology mints appears in the specification.

    ``rendered`` maps IRIs already defined elsewhere in the page to their
    anchor; ``taken_ids`` holds every id already used, so a new anchor never
    collides with one (``dprod:OperandSource`` and ``dprod:operandSource``
    differ only in case).
    """
    vocab = contracts_vocabulary
    subjects = sorted(
        {s for s in vocab.subjects() if is_dprod_term(s) and str(s) not in rendered
         and (s, RDF.type, _OWL.Ontology) not in vocab and s != URIRef(ontology_namespace_iri)},
        key=str,
    )
    anchors = dict(rendered)
    for subject in subjects:
        local = str(subject).replace(ontology_namespace_iri, "")
        anchor = local.lower()
        if anchor in taken_ids:
            anchor = f"term-{anchor}"
        taken_ids.add(anchor)
        anchors[str(subject)] = anchor

    def term(subject) -> VocabularyTerm:
        types = [_ref(g, t, anchors) for t in sorted(vocab.objects(subject, RDF.type), key=str)
                 if t != _OWL.NamedIndividual]
        rng = vocab.value(subject, RDFS.range)
        members = None
        one_of = vocab.value(subject, _OWL.oneOf)
        if one_of is not None:
            members = [(*_ref(g, m, anchors), str(m)) for m in Collection(vocab, one_of)]
        top = sorted(vocab.objects(subject, SKOS.hasTopConcept), key=str)
        if top:
            members = [(*_ref(g, c, anchors), str(c)) for c in top]
        scheme = vocab.value(subject, SKOS.inScheme)
        facts = []
        for predicate in (DCTERMS.conformsTo, DPROD_NS.carriesTimeZone,
                          DPROD_NS.operandSource, DPROD_NS.operandProperty):
            for value in vocab.objects(subject, predicate):
                name = g.namespace_manager.normalizeUri(predicate)
                if isinstance(value, Literal):
                    facts.append((name, html.escape(str(value))))
                else:
                    href, shown = _ref(g, value, anchors)
                    facts.append((name, f'<a href="{href}">{shown}</a>'))
        return VocabularyTerm(
            iri=str(subject),
            name=g.namespace_manager.normalizeUri(subject),
            anchor=anchors[str(subject)],
            types=types,
            label=_text(vocab, subject, SKOS.prefLabel, RDFS.label),
            description=_text(vocab, subject, SKOS.definition, DCTERMS.description),
            comment=_text(vocab, subject, RDFS.comment),
            range=_ref(g, rng, anchors) if rng is not None else None,
            members=members,
            scheme=_ref(g, scheme, anchors) if scheme is not None else None,
            facts=facts or None,
        )

    def is_a(subject, *classes) -> bool:
        return any((subject, RDF.type, c) in vocab for c in classes)

    properties = [s for s in subjects if is_a(s, RDF.Property, _OWL.ObjectProperty, _OWL.DatatypeProperty)]
    classes = [s for s in subjects if is_a(s, _OWL.Class)]
    schemes = [s for s in subjects if is_a(s, SKOS.ConceptScheme)]
    concepts = [s for s in subjects if is_a(s, SKOS.Concept)]
    operands = [s for s in subjects if is_a(s, _ODRL.LeftOperand)]
    grouped = set(properties) | set(classes) | set(schemes) | set(concepts) | set(operands)
    individuals = [s for s in subjects if s not in grouped]

    ordered_concepts = []
    for scheme in schemes:
        for concept in sorted(vocab.objects(scheme, SKOS.hasTopConcept), key=str):
            if concept in concepts:
                ordered_concepts.append(concept)
    ordered_concepts += [c for c in concepts if c not in ordered_concepts]

    groups = [
        VocabularyGroup(
            "Properties without a domain", f"{id_prefix}-properties",
            "These properties deliberately declare no rdfs:domain, so any resource may use them.",
            [term(s) for s in properties]),
        VocabularyGroup(
            "Enumerated classes", f"{id_prefix}-classes",
            "Classes whose members are a closed, named set of individuals.",
            [term(s) for s in classes]),
        VocabularyGroup(
            "Named individuals", f"{id_prefix}-individuals",
            "Individuals the profile defines, such as the operand sources and the built-in schedule formats.",
            [term(s) for s in individuals]),
        VocabularyGroup(
            "Left operands", f"{id_prefix}-operands",
            "Left operands the profile defines, with their operand bindings.",
            [term(s) for s in operands]),
        VocabularyGroup(
            "Concept schemes", f"{id_prefix}-schemes",
            scheme_intro,
            [term(s) for s in schemes]),
        VocabularyGroup(
            "Concepts", f"{id_prefix}-concepts",
            "The concepts of the schemes above.",
            [term(s) for s in ordered_concepts]),
    ]
    return [group for group in groups if group.terms]


def core_concept_vocabulary_groups(
    g: Graph,
    core_vocabulary: Graph,
    rendered: dict,
    taken_ids: set,
) -> list[VocabularyGroup]:
    """The SKOS concept schemes of the core ontology and their concepts.

    The core class loop renders only shape-targeted classes, so the optional
    reference schemes (``dprod:DataProductLifecycleStatus``) and their
    concepts are rendered here, the same way the contracts vocabulary is.
    """
    selected = Graph(namespace_manager=core_vocabulary.namespace_manager)
    for subject in set(core_vocabulary.subjects(RDF.type, SKOS.ConceptScheme)) | set(
            core_vocabulary.subjects(RDF.type, SKOS.Concept)):
        if is_dprod_term(subject):
            for triple in core_vocabulary.triples((subject, None, None)):
                selected.add(triple)
    return contract_vocabulary_groups(
        g, selected, rendered, taken_ids,
        id_prefix="core-vocabulary",
        scheme_intro="Optional SKOS concept schemes shipped with the core ontology.",
    )
