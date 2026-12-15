"""The project-site pilot is authored content, not another web application."""
import pathlib
import json
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONTENT = ROOT / "publication" / "project-site"


class ProjectSiteTests(unittest.TestCase):
    def test_static_routes_are_source_owned_markdown(self):
        routes = {"index.md": "/", "why.md": "/why/", "concepts.md": "/concepts/", "adopt.md": "/adopt/", "roadmap.md": "/roadmap/"}
        self.assertEqual(set(path.name for path in CONTENT.iterdir()), set(routes) | {"assets"})
        for name, route in routes.items():
            source = (CONTENT / name).read_text()
            self.assertIn(f"permalink: {route}\n", source)
            self.assertIn("  subject: urn:dprod:project-site:page:", source)
            self.assertRegex(source, r"(?m)^# .+")
            self.assertNotIn("<div", source)
            self.assertNotIn("className=", source)
            for target in re.findall(r"\]\(([^)]+)\)", source):
                if target.endswith(".md") and target != "spec-versions.md":
                    self.assertTrue((CONTENT / target).is_file(), target)

    def test_specification_inventory_is_collected_and_retained_in_the_graph(self):
        home = (CONTENT / "index.md").read_text()
        self.assertIn("https://ekgf.org/dprod/spec-versions/", home)
        self.assertFalse((CONTENT / "spec-versions.md").exists())
        configuration = (ROOT / "publication" / "project-site.ttl").read_text()
        self.assertNotIn('ga:kind', configuration)
        self.assertIn('ga:documentorType ga:PublicationInventoryDocumentor', configuration)
        self.assertIn('ga:url "spec-versions/"', configuration)
        # The publication URL is hosting configuration, supplied per build.
        self.assertNotIn('thisVersion', configuration)
        manifest = json.loads((ROOT / 'publication/publications.json').read_text())
        self.assertEqual(manifest['pull_requests']['exclude_branch_prefixes'], ['dependabot/'])
        self.assertEqual(manifest['publications'][0]['label'], 'DPROD 1.0 (Beta)')

    def test_ci_retains_a_static_project_preview(self):
        workflow = (ROOT / ".github" / "workflows" / "grapharch-pages.yml").read_text()
        self.assertIn("Rebuild every selected source", workflow)
        self.assertIn("--manifest publication/publications.json", workflow)
        self.assertIn("output/grapharch-pages/website/", workflow)
        self.assertIn("include-hidden-files: true", workflow)

    def test_concepts_pairs_the_introduction_with_its_figure(self):
        source = (CONTENT / "concepts.md").read_text()
        metadata, body = source.split("---", 2)[1:]
        self.assertIn("  hero: landing\n", metadata)
        # GraphArch uses the last figure before the cards for its two-column layout.
        intro = body.split("### Data Product", 1)[0]
        self.assertRegex(
            intro,
            r"(?s)<figure markdown>\s*!\[[^]]+\]\(assets/dprod-overview-model\.svg\)"
            r"\s*<figcaption>[^<]+</figcaption>\s*</figure>\s*$",
        )

    def test_home_overview_panel_is_selected_in_source_content(self):
        source = (CONTENT / "index.md").read_text()
        self.assertIn("  panel_sections: [what-is-dprod]\n", source)
        self.assertIn("## What is DPROD?", source)

    def test_code_examples_have_explicit_language(self):
        source = (CONTENT / "adopt.md").read_text()
        self.assertIn("```json\n", source)
        self.assertIn("```text\nObject Management Group", source)


if __name__ == "__main__":
    unittest.main()
