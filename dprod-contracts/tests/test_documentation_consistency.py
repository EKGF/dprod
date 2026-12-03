from pathlib import Path
import re
import unittest

from rdflib import Graph, Namespace, RDF, URIRef


CONTRACTS_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = CONTRACTS_DIR / "docs"

DCT = Namespace("http://purl.org/dc/terms/")
DPROD = Namespace("https://ekgf.org/dprod/spec/develop/")
ODRL = Namespace("http://www.w3.org/ns/odrl/2/")
SH = Namespace("http://www.w3.org/ns/shacl#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
RDFS = Namespace("http://www.w3.org/2000/01/rdf-schema#")

CONTRACTS_ONTOLOGY = URIRef("https://ekgf.org/dprod/spec/develop/contracts/")
DPROD_PROFILE = URIRef("https://ekgf.org/dprod/spec/develop/contracts/profile/")
SET_SHAPE = URIRef("https://ekgf.org/dprod/spec/develop/contracts/shapes/SetShape")


class DocumentationConsistencyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.ontology = Graph().parse(CONTRACTS_DIR / "dprod-contracts.ttl")
        cls.profile = Graph().parse(CONTRACTS_DIR / "dprod-contracts-prof.ttl")
        cls.shapes = Graph().parse(CONTRACTS_DIR / "dprod-contracts-shapes.ttl")

    def read(self, relative_path: str) -> str:
        return (CONTRACTS_DIR / relative_path).read_text(encoding="utf-8")

    def test_negation_code_example_is_separate_from_explanatory_prose(self) -> None:
        term = DPROD["not"]
        examples = list(self.ontology.objects(term, SKOS.example))
        self.assertEqual(len(examples), 1)
        example = str(examples[0])
        parsed = Graph().parse(data=(
            "@prefix odrl: <http://www.w3.org/ns/odrl/2/> .\n"
            "@prefix dprod: <https://ekgf.org/dprod/spec/develop/> .\n" + example
        ), format="turtle")
        self.assertEqual(RDF.List, self.ontology.value(term, RDFS.range))
        (operand,) = parsed.objects(None, term)
        self.assertEqual(1, len(list(parsed.items(operand))))
        self.assertIn("_:lc a odrl:LogicalConstraint", example)
        self.assertIn("\n", example)
        comment = str(self.ontology.value(term, RDFS.comment))
        self.assertIn("DPROD adds dprod:not", comment)
        self.assertNotIn("_:lc", comment)

    def test_formal_semantics_subsection_numbers_are_unique(self) -> None:
        formal_semantics = self.read("docs/formal-semantics.md")
        subsection_numbers = re.findall(r"^### (\d+\.\d+)\b", formal_semantics, re.MULTILINE)

        duplicates = sorted(
            number for number in set(subsection_numbers) if subsection_numbers.count(number) > 1
        )
        self.assertEqual([], duplicates)

    def test_accepts_offer_definition_matches_the_ontology(self) -> None:
        specification = self.read("docs/specification.md")
        definition = str(
            self.ontology.value(
                URIRef("https://ekgf.org/dprod/spec/develop/acceptsOffer"),
                DCT.description,
            )
        )

        self.assertIn(f"| **Definition** | {definition}", specification)

    def test_set_target_documentation_matches_optional_shape_cardinality(self) -> None:
        target_property_shapes = [
            property_shape
            for property_shape in self.shapes.objects(SET_SHAPE, SH.property)
            if self.shapes.value(property_shape, SH.path) == ODRL.target
        ]
        self.assertEqual(1, len(target_property_shapes))
        self.assertIsNone(self.shapes.value(target_property_shapes[0], SH.minCount))

        specification = self.read("docs/specification.md")
        writer_guide = self.read("docs/policy-writers-guide.md")
        self.assertIn("| `odrl:target` | ODRL | 0..* |", specification)
        self.assertIn("may declare `odrl:target`", specification)
        self.assertIn("A policy-level `odrl:target` is optional", writer_guide)

    def test_readme_uses_the_normative_evaluation_result_fields(self) -> None:
        readme = self.read("README.md")
        expected_fields = (
            "decision:",
            "grantorDuties:",
            "granteeDuties:",
            "violations:",
            "inputProvenance:",
            "explanation:",
        )

        for field in expected_fields:
            with self.subTest(field=field):
                self.assertIn(field, readme)
        self.assertNotIn("assignerDuties:", readme)
        self.assertNotIn("assigneeDuties:", readme)
        self.assertIn(
            "Eval : Request × Set<Policy> × Σ × WorldSnapshot → Success(Result) | Failure(EvaluationError)",
            readme,
        )
        self.assertNotIn("Decision x DutySet", readme)

    def test_deleted_select_extension_is_not_advertised(self) -> None:
        readme = self.read("README.md")
        overview = self.read("docs/overview.md")

        self.assertNotIn("DataContract, path, select", readme)
        self.assertNotIn("path, select, RuntimeReference", overview)

    def test_operand_binding_documentation_rejects_traversal(self) -> None:
        self.assertFalse(any(self.ontology.triples((DPROD.path, None, None))))

        source_comment = str(
            self.ontology.value(
                DPROD.operandSource,
                URIRef("http://www.w3.org/2000/01/rdf-schema#comment"),
            )
        )
        property_comment = str(
            self.ontology.value(
                DPROD.operandProperty,
                URIRef("http://www.w3.org/2000/01/rdf-schema#comment"),
            )
        )

        for source in ("requestSource", "stateSource", "contextSource"):
            with self.subTest(source=source):
                self.assertIn(source, source_comment)
        self.assertIn("RDF lists", property_comment)
        self.assertIn("multi-step traversal", property_comment)

    def test_profile_title_and_modified_date_match_the_contracts_ontology(self) -> None:
        self.assertEqual(
            self.ontology.value(CONTRACTS_ONTOLOGY, DCT.title),
            self.profile.value(DPROD_PROFILE, DCT.title),
        )
        self.assertEqual(
            self.ontology.value(CONTRACTS_ONTOLOGY, DCT.modified),
            self.profile.value(DPROD_PROFILE, DCT.modified),
        )

    def test_named_duty_profile_context_is_documented(self) -> None:
        contracts_guide = self.read("docs/contracts-guide.md")
        self.assertIn(
            "Named duties obtain their DPROD profile context from the containing policy",
            contracts_guide,
        )


if __name__ == "__main__":
    unittest.main()
