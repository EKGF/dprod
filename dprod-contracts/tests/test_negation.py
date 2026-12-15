"""DPROD's unary ODRL operand takes a singleton RDF list."""
from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph

ROOT = Path(__file__).resolve().parents[1]
PREFIXES = """
@prefix odrl: <http://www.w3.org/ns/odrl/2/> .
@prefix dprod: <https://ekgf.org/dprod/spec/develop/> .
@prefix ex: <https://example.org/> .
ex:c a odrl:Constraint ;
    odrl:leftOperand odrl:dateTime ;
    odrl:operator odrl:eq ;
    odrl:rightOperand "2026-01-01T00:00:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> .
"""


class NegationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shapes = Graph().parse(ROOT / "dprod-contracts-shapes.ttl")

    def test_only_one_constraint_in_a_list_is_valid(self):
        for value in ("(ex:c)", "ex:c", "()", "(ex:c ex:c)", "(42)", "(ex:unknown)",
                      "(ex:c) ; odrl:and (ex:c ex:c)", "(ex:c) ; odrl:and (ex:c), (ex:c)", "(ex:c), (ex:c) ; odrl:or (ex:c ex:c)"):
            with self.subTest(value=value):
                graph = Graph().parse(data=PREFIXES + f"""
                    ex:negation a odrl:LogicalConstraint ; dprod:not {value} .
                """, format="turtle")
                conforms, _, report = validate(graph, shacl_graph=self.shapes)
                self.assertEqual(value == "(ex:c)", conforms, report)

    def test_direct_operand_cannot_escape_validation_by_omitting_type(self):
        graph = Graph().parse(data=PREFIXES + "ex:negation dprod:not ex:c .", format="turtle")
        self.assertFalse(validate(graph, shacl_graph=self.shapes)[0])
