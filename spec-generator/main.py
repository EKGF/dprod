import json
import re
import os
import shutil
import subprocess

from rdflib import Graph, XSD, OWL, PROV, RDFS, SH

from functions import *
from node_shape import NodeShape
from property_shape import PropertyShape
from jinja import generate_spec_page

from globals import ontology_namespace_iri, shapes_graph_ns_iri, contracts_shapes_ns_iri, LINKEDIN
from jsonld_context import ApplicationContext, SimpleContext
from contract_sections import (
    split_node_shapes, contract_extension_properties, contract_vocabulary_groups,
    core_concept_vocabulary_groups,
)


def detect_branch() -> str:
    # Vercel exposes the branch directly; fall back to a local git call so
    # local builds render a sensible "Commit history" link too.
    env_branch = os.environ.get("VERCEL_GIT_COMMIT_REF")
    if env_branch:
        return env_branch
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            check=True, capture_output=True, text=True,
        )
        return result.stdout.strip() or "main"
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "main"


def branch_slug(branch: str) -> str:
    """The branch name as it appears in a /spec/<slug>/ URL.

    Slashes become dashes, matching site/src/lib/spec-versions.ts. The raw
    branch name is still what ReSpec's `github` config needs for its commit
    history link, so both are passed to the template.
    """
    return branch.replace("/", "-")


def detect_publish_date(g) -> str:
    """The publication date of this version, from `dct:issued` on the ontology.

    ReSpec runs in the reader's browser, and with no `publishDate` it defaults
    to the day the page is *viewed*. Every build therefore claimed to have been
    published today — including the frozen 1.0 archive, whose header changed
    date every morning (issue #253).

    The date is read from a triple rather than derived from git history. A
    commit date would mean any maintenance change — retiring a URL, fixing a
    typo — silently republished the standard. Issuing a version is a decision,
    so it is recorded as one.
    """
    issued = g.value(URIRef(ontology_namespace_iri), DCTERMS.issued)
    if issued is None:
        raise RuntimeError(
            f"<{ontology_namespace_iri}> has no dct:issued. The spec's "
            "publication date is authored in dprod-ontology.ttl; add the "
            "triple rather than letting ReSpec fall back to today's date."
        )
    return str(issued)


# Define a function to add classes and properties to the context
def add_to_context(g, node_shape_iri, node_shapes: dict):
    if not is_node_shape(g, node_shape_iri):  # we're at this point only interested in the NodeShapes
        return
    if node_shapes.get(node_shape_iri) is not None:
        return
    # Helper NodeShapes (e.g. NonEmptyClausesConstraint, RejectXoneShape)
    # have no sh:targetClass — they are referenced via sh:node or
    # sh:targetSubjectOf. Skip them: they are not class definitions.
    if g.value(node_shape_iri, SH.targetClass) is None:
        return
    # Reject*Shape NodeShapes are profile-level forbid rules that
    # target an ODRL class only to ban its use; they are not DPROD
    # vocabulary entries and would otherwise render as empty sections.
    local_name = str(node_shape_iri).rsplit('/', 1)[-1].rsplit('#', 1)[-1]
    if local_name.startswith("Reject") and local_name.endswith("Shape"):
        return

    node_shape = NodeShape(shape_iri=node_shape_iri, g=g)
    node_shapes[node_shape_iri] = node_shape

    for property_shape_iri in node_shape.property_iris(g):
        PropertyShape(node_shape=node_shape, shape_iri=property_shape_iri, g=g)


def rendered_anchors(classes, contract_classes, extension_properties) -> tuple[dict, set]:
    """Map each DPROD term the class and extension sections define to its
    anchor, and collect every id the page already uses, including the static
    ones in the template."""
    rendered = {}
    taken = set(re.findall(r'\bid=["\']([^"\'{}]+)["\']', open('respec/template.html', encoding='utf-8').read()))
    for cls in classes:
        taken.add(cls.html_id())
        for prop in cls.properties.values():
            taken.add(prop.anchor_id())
    for cls in contract_classes:
        rendered[str(cls.axiom_iri)] = cls.html_id()
        taken.add(cls.html_id())
        for prop in cls.properties.values():
            taken.add(prop.anchor_id())
            if str(prop.axiom_iri).startswith(ontology_namespace_iri):
                rendered.setdefault(str(prop.axiom_iri), prop.anchor_id())
    for prop in extension_properties:
        rendered[prop.iri] = prop.html_id()
        taken.add(prop.html_id())
    return rendered, taken


def main():
    print("Generating the specification...")

    g = load_ontologies()
    node_shapes = {}
    for class_uri in g.subjects():
        add_to_context(g, class_uri, node_shapes)

    # Core DPROD examples and Data Contracts examples render as separate
    # sections; the contracts ones live one level down (issue #258).
    examples = load_examples("./examples/", black_list=["contracts"])
    contract_examples = load_examples("./examples/contracts/")
    # The contract examples build on one another, so they are ordered
    # explicitly rather than by directory listing.
    contract_example_order = [
        'Data Offer And Contract',
        'Provider Duties',
        'Lifecycle And Versioning',
        'Data Use Policy',
        'Collections And Target Inheritance',
        'Evaluation Context',
        'Odcs Mapping',
    ]
    contract_examples.sort(key=lambda e: (
        contract_example_order.index(e.name) if e.name in contract_example_order else len(contract_example_order),
        e.name,
    ))

    # The contracts shapes file targets ODRL classes as well as DPROD ones.
    # Only DPROD-defined classes are rendered as class definitions; ODRL
    # classes are documented by ODRL itself and the profile's constraints on
    # them are described in prose (issue #258).
    core_node_shapes, contract_node_shapes = split_node_shapes(node_shapes)

    # TODO: Create a special annotation predicate called something like `preferredSortOrder` that has a value 
    # of type xsd:string and has values like '00001', '00002', etc. to allow for deviating from the default
    # alphabetical order of classes and properties based on the value of `rdfs:label`.
    # This would allow us to remove this DPROD specific list from the code.
    classes = reorder_list(core_node_shapes, [
        'DataProduct',
        'Port',
        'DataService',
        'Distribution',
        'Dataset',
        'InformationSensitivityClassification',
        'SecuritySchemaType',
        'Enumeration',
    ])

    contract_classes = reorder_list(contract_node_shapes, [
        'DataOffer',
        'DataContract',
        'EvaluationContext',
    ])

    extension_properties = contract_extension_properties(g)
    rendered, taken_ids = rendered_anchors(classes, contract_classes, extension_properties)
    core_groups = core_concept_vocabulary_groups(
        g,
        Graph().parse('./ontology/dprod/dprod-ontology.ttl', format='ttl'),
        rendered,
        taken_ids,
    )
    vocabulary_groups = contract_vocabulary_groups(
        g,
        Graph().parse('./dprod-contracts/dprod-contracts.ttl', format='ttl'),
        rendered,
        taken_ids,
    )

    if os.path.exists('dist'):
        shutil.rmtree('dist')

    os.makedirs('dist/assets')

    # generate_class_and_property_pages(classes)

    generate_spec_page({
        'classes': classes,
        'contract_classes': contract_classes,
        'contract_extension_properties': extension_properties,
        'core_vocabulary_groups': core_groups,
        'contract_vocabulary_groups': vocabulary_groups,
        'examples': examples,
        'contract_examples': contract_examples,
        'branch': detect_branch(),
        'branch_slug': branch_slug(detect_branch()),
        'publish_date': detect_publish_date(g),
    })

    g_ontology = load_dprod_ontology()
    g_shapes = load_dprod_shapes()
    
    jsonld_context_ontology = {
            "@version": 1.1,
            "dprod": ontology_namespace_iri,
            "xsd": str(XSD),
            "owl": str(OWL),
            "dcat": str(DCAT),
            "dct": str(DCTERMS),
            "prov": str(PROV),
            "rdfs": str(RDFS),
            "rdf": str(RDF),
            "sh": str(SH),
            "linkedin": str(LINKEDIN)
    }

    jsonld_context_shapes = {
        "@version": 1.1,
        "dprod": ontology_namespace_iri,
        "dprod-shapes": shapes_graph_ns_iri,
        "xsd": str(XSD),
        "owl": str(OWL),
        "dcat": str(DCAT),
        "dct": str(DCTERMS),
        "prov": str(PROV),
        "rdfs": str(RDFS),
        "rdf": str(RDF),
        "sh": str(SH),
        "odrl": str(ODRL2),
        "linkedin": str(LINKEDIN),
    }

    with open('dist/dprod.jsonld', mode='x', encoding='utf-8') as f:
        print(f"Generating RDF JSON-LD - on its own: ./{f.name}")
        f.write(g_ontology.serialize(
            format='json-ld',
            base=ontology_namespace_iri,
            indent=4,
            context=jsonld_context_ontology,
            auto_compact=True
        ))

    # The application-facing context is NOT the same artifact as the prefix map
    # used to compact the ontology above: instance documents need type coercion
    # so that IRI-valued properties expand to resources rather than literals.
    # See jsonld_context.py and issue #246.
    with open('dist/dprod-context.jsonld', mode='x', encoding='utf-8') as f:
        print(f"Generating JSON-LD context: ./{f.name}")
        json.dump(ApplicationContext(g_ontology).as_document(), f, indent=4)
        f.write('\n')

    # The bare-term convenience context the examples use: the same coercions,
    # plus `outputPort`, `title`, `id`, `type` and so on. See SimpleContext.
    with open('dist/dprod-simple.jsonld', mode='x', encoding='utf-8') as f:
        print(f"Generating JSON-LD context: ./{f.name}")
        json.dump(SimpleContext(g_ontology).as_document(), f, indent=4)
        f.write('\n')

    with open('dist/dprod-all.jsonld', mode='x', encoding='utf-8') as f:
        print(f"Generating RDF JSON-LD - all: ./{f.name}")
        f.write(g.serialize(
            format='json-ld',
            base=ontology_namespace_iri,
            indent=4,
            context=jsonld_context_shapes,
            auto_compact=True
        ))

    # with open('dist/dprod.ttl', mode='x', encoding='utf-8') as f:
    #     print(f"Generating RDF Turtle - on its own: ./{f.name}")
    #     f.write(g_ontology.serialize(format='turtle', base=ontology_namespace_iri))

    with open('dist/dprod-all.ttl', mode='x', encoding='utf-8') as f:
        print(f"Generating RDF Turtle - all: ./{f.name}")
        f.write(g.serialize(format='turtle', base=ontology_namespace_iri))

    with open('dist/dprod.rdf', mode='x', encoding='utf-8') as f:
        print(f"Generating RDF/XML - on its own: ./{f.name}")
        f.write(g_ontology.serialize(format='pretty-xml', base=ontology_namespace_iri))

    with open('dist/dprod-all.rdf', mode='x', encoding='utf-8') as f:
        print(f"Generating RDF/XML - all: ./{f.name}")
        f.write(g.serialize(format='pretty-xml', base=ontology_namespace_iri))

    with open('dist/dprod-shapes.ttl', mode='x', encoding='utf-8') as f:
        print(f"Generating SHACL Ontology Turtle - on its own: ./{f.name}")
        f.write(g_shapes.serialize(format='turtle', base=shapes_graph_ns_iri))

    with open('dist/dprod-shapes.jsonld', mode='x', encoding='utf-8') as f:
        print(f"Generating SHACL Ontology JSON-LD - on its own: ./{f.name}")
        f.write(g_shapes.serialize(format='json-ld', base=shapes_graph_ns_iri, indent=4, context=jsonld_context_shapes))

    with open('dist/dprod-shapes.rdf', mode='x', encoding='utf-8') as f:
        print(f"Generating SHACL Ontology RDF/XML - on its own: ./{f.name}")
        f.write(g_shapes.serialize(format='pretty-xml', base=shapes_graph_ns_iri))

    for asset in os.listdir('assets'):
        print(f"Copying asset: {asset}")
        shutil.copy2(f'assets/{asset}', 'dist/assets')
        
    shutil.copy2('assets/favicon.ico', 'dist')

    print("Copying dprod.ttl")
    shutil.copy2('ontology/dprod/dprod-ontology.ttl', 'dist/dprod.ttl')
    print("Copying dprod-shapes.ttl")
    shutil.copy2('ontology/dprod/dprod-shapes.ttl', 'dist/dprod-shapes.ttl')
    print("Copying dprod-prof.ttl")
    shutil.copy2('ontology/dprod/dprod-prof.ttl', 'dist/dprod-prof.ttl')
    print("Copying dprod-contracts.ttl")
    shutil.copy2('dprod-contracts/dprod-contracts.ttl', 'dist/dprod-contracts.ttl')
    print("Copying dprod-contracts-shapes.ttl")
    shutil.copy2('dprod-contracts/dprod-contracts-shapes.ttl', 'dist/dprod-contracts-shapes.ttl')
    print("Copying dprod-contracts-prof.ttl")
    shutil.copy2('dprod-contracts/dprod-contracts-prof.ttl', 'dist/dprod-contracts-prof.ttl')

    print("Specification generated successfully!")


if __name__ == "__main__":
    main()
