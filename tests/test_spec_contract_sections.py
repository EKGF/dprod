"""The Data Contracts sections of the generated specification (issue #258).

The contracts SHACL file targets ODRL classes as well as DPROD classes, and
before #258 every one of those shapes rendered as a DPROD class definition in
the "Data Product Model" section, so the spec listed ``odrl:Policy``,
``odrl:Set`` and ``odrl:Offer`` as if DPROD had defined them. These tests pin
the split the generator now makes.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "spec-generator"))

from rdflib import Graph  # noqa: E402
from rdflib.namespace import ODRL2  # noqa: E402

import globals  # noqa: E402
from contract_sections import (  # noqa: E402
    contract_extension_properties,
    contract_vocabulary_groups,
    core_concept_vocabulary_groups,
    split_node_shapes,
)
from main import add_to_context  # noqa: E402


def local_graph() -> Graph:
    """The ontology and shapes, without the remote DCAT fetch the build does."""
    graph = Graph()
    for path in (
        "ontology/dprod/dprod-ontology.ttl",
        "ontology/dprod/dprod-shapes.ttl",
        "dprod-contracts/dprod-contracts.ttl",
        "dprod-contracts/dprod-contracts-shapes.ttl",
    ):
        graph.parse(REPOSITORY_ROOT / path, format="ttl")
    return graph


class ContractSectionsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.graph = local_graph()
        cls.node_shapes: dict = {}
        for subject in cls.graph.subjects():
            add_to_context(cls.graph, subject, cls.node_shapes)
        cls.core, cls.contracts = split_node_shapes(cls.node_shapes)

    def test_contract_classes_are_exactly_the_dprod_contract_terms(self) -> None:
        self.assertEqual(
            {"DataOffer", "DataContract", "EvaluationContext", "Schedule", "ScheduleFormat"},
            {shape.name for shape in self.contracts},
        )

    def test_no_odrl_class_renders_as_a_dprod_class(self) -> None:
        for shape in self.core + self.contracts:
            with self.subTest(shape=shape.name):
                self.assertFalse(
                    str(shape.axiom_iri).startswith(str(ODRL2)),
                    f"{shape.name} targets an ODRL class and must not render as a DPROD class.",
                )

    def test_core_classes_contain_no_contracts_shapes(self) -> None:
        for shape in self.core:
            with self.subTest(shape=shape.name):
                self.assertFalse(
                    str(shape.shape_iri).startswith(globals.contracts_shapes_ns_iri)
                )

    def test_no_rejection_shape_renders_as_a_class(self) -> None:
        for shape in self.core + self.contracts:
            with self.subTest(shape=shape.name):
                self.assertFalse(shape.name.startswith("Reject"))

    def test_extension_properties_cover_the_duty_extensions(self) -> None:
        names = {prop.name for prop in contract_extension_properties(self.graph)}
        for expected in (
            "dprod:deadline",
            "dprod:subjectOfDuty",
            "dprod:objectOfDuty",
            "dprod:dutyState",
            "dprod:operandSource",
            "dprod:operandProperty",
            "dprod:not",
        ):
            with self.subTest(property=expected):
                self.assertIn(expected, names)

    def test_every_contracts_term_is_defined_somewhere_in_the_spec(self) -> None:
        """Terms without a shape or an ODRL domain (dprod:schedule, the
        operand sources, the schedule formats, the concept schemes and their
        concepts) used to be missing from the rendered specification."""
        vocabulary = Graph().parse(
            REPOSITORY_ROOT / "dprod-contracts" / "dprod-contracts.ttl", format="ttl"
        )
        rendered = {}
        for shape in self.contracts:
            rendered[str(shape.axiom_iri)] = shape.html_id()
            for prop in shape.properties.values():
                rendered.setdefault(str(prop.axiom_iri), prop.anchor_id())
        for prop in contract_extension_properties(self.graph):
            rendered[prop.iri] = prop.html_id()
        groups = contract_vocabulary_groups(self.graph, vocabulary, rendered, set(rendered.values()))
        listed = {term.iri for group in groups for term in group.terms}
        dprod = globals.ontology_namespace_iri
        for local in (
            "schedule", "OperandSource", "requestSource", "stateSource", "contextSource",
            "currentAgent", "PosixCrontabScheduleFormat", "Rfc5545ScheduleFormat",
            "DataContractLifecycleStatus", "DutyStateScheme", "Pending", "Published",
        ):
            with self.subTest(term=local):
                self.assertIn(dprod + local, listed)
        self.assertTrue(listed.isdisjoint(rendered))


    def test_core_lifecycle_concepts_are_rendered(self) -> None:
        core = Graph().parse(REPOSITORY_ROOT / "ontology" / "dprod" / "dprod-ontology.ttl", format="ttl")
        taken = {"design", "build"}
        groups = core_concept_vocabulary_groups(self.graph, core, {}, taken)
        listed = {term.iri for group in groups for term in group.terms}
        dprod = globals.ontology_namespace_iri
        self.assertEqual(
            {dprod + n for n in ("DataProductLifecycleStatus", "Ideation", "Design", "Build",
                                 "Deploy", "Consume", "Retire")},
            listed,
        )
        self.assertEqual({"core-vocabulary-schemes", "core-vocabulary-concepts"},
                         {group.anchor for group in groups})
        anchors = [term.anchor for group in groups for term in group.terms]
        self.assertEqual(len(anchors), len(set(anchors)))
        self.assertIn("term-design", anchors)


if __name__ == "__main__":
    unittest.main()
