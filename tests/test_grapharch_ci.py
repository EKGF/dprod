"""GraphArch builds the exact DPROD revision with its latest release."""
from pathlib import Path
import re
import sys
import unittest

from rdflib import Graph, Namespace, URIRef

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / '.github/workflows'
PAGES = WORKFLOWS / 'grapharch.yml'
BUILD = WORKFLOWS / 'grapharch-publication-build.yml'
STEP = r'(?m)^        uses: (EKGF/grapharch/\.github/actions/grapharch@latest)\n((?:        .*\n)+)'
GA = Namespace('https://ekgf.org/ontology/grapharch#')
PROJECT = URIRef('urn:dprod-showcase:project')
sys.path.insert(0, str(ROOT / 'scripts'))


class GrapharchCITests(unittest.TestCase):
    def test_both_workflows_build_the_same_way(self):
        steps = [re.findall(STEP, path.read_text()) for path in (PAGES, BUILD)]
        self.assertEqual(len(steps[0]), 1)
        self.assertEqual(*steps)
        self.assertIn('mode: build\n', steps[0][0][1])

    def test_versions_are_declared_in_the_definitions(self):
        graph = Graph().parse(ROOT / 'publication/definitions/develop.ttl')
        revisions = set(graph.objects(PROJECT, GA.contentRevision))
        self.assertIn(GA.OpenPullRequests, revisions)
        found = {str(graph.value(revision, GA.gitRef)): str(graph.value(revision, GA.thisVersion))
                 for revision in revisions - {GA.OpenPullRequests}}
        self.assertEqual(found, {'main': 'https://ekgf.org/dprod/spec/main/',
                                 'develop': 'https://ekgf.org/dprod/spec/develop/'})
        release = graph.value(predicate=GA.gitRef, object=graph.value(URIRef('urn:dprod:release'), GA.gitRef))
        self.assertTrue((ROOT / str(graph.value(release, GA.definitions))).is_file())

    def test_github_pages_is_the_only_grapharch_deployment(self):
        publishers = {path.name for path in WORKFLOWS.glob('*.yml') if 'actions/deploy-pages@' in path.read_text()}
        self.assertEqual(publishers, {'grapharch.yml'})
        text = PAGES.read_text()
        self.assertIn('path: output/grapharch/site', text)
        self.assertNotIn('secrets.', text)

    def test_the_published_build_knows_the_default_branch(self):
        text = PAGES.read_text()
        self.assertLess(text.index('run: git remote set-head origin develop\n'), text.index('mode: build\n'))

    def test_publication_runs_queue_and_never_cancel_a_deploy(self):
        workflow = PAGES.read_text(encoding='utf-8')
        self.assertRegex(workflow, r"(?m)^concurrency:\n(?:  .*\n)*?  group: grapharch-pages-.*'publication'")
        self.assertRegex(workflow, r'(?m)^  cancel-in-progress: false$')
        self.assertNotIn('cancel-in-progress: true', workflow)

    def test_deployed_site_checks_establish_public_reader_access(self):
        smoke = PAGES.read_text().split('- name: Verify the public website and specifications', 1)[1]
        self.assertNotIn('token', smoke.lower())
        self.assertIn('--base-url https://ekgf.org/dprod/', smoke)
        self.assertIn('--revision "${{ needs.build.outputs.revision }}"', smoke)

    def test_the_check_after_deployment_finds_absolute_links_to_the_site(self):
        from verify_publication_site import DeployedSite, ROUTES
        self.assertEqual(len(ROUTES), len(set(ROUTES)))
        site = DeployedSite('https://ekgf.org/dprod/')
        self.assertEqual(site.absolute_internal_links(
            '<link rel="canonical" href="https://ekgf.org/dprod/"><a href="why/">a</a>'
            '<a href="/dprod/adopt/">b</a><a href="https://ekgf.org/about/">c</a>'), ['/dprod/adopt/'])

    def test_only_the_deployment_can_write_pages(self):
        build = PAGES.read_text().split('  deploy:')[0]
        self.assertNotIn('pages: write', build)
        self.assertNotIn('id-token: write', build)
        self.assertNotIn('set -e', PAGES.read_text())

    def test_pull_request_gate_builds_the_merged_result(self):
        text = BUILD.read_text()
        self.assertRegex(text, r'(?m)^  pull_request:$')
        self.assertNotIn('pull_request_target', text)
        self.assertRegex(text, r'(?m)^  publication-build:$')
        self.assertRegex(text, r'(?m)^    name: publication-build$')
        # The default checkout of a pull_request run is the merge commit.
        self.assertNotRegex(text, r'(?m)^          ref:')
        branch, build = text.index('run: git branch --force develop HEAD\n'), text.index('mode: build\n')
        self.assertLess(branch, build)

    def test_pull_request_gate_is_read_only_and_secretless(self):
        text = BUILD.read_text()
        self.assertRegex(text, r'(?ms)^permissions:\n  contents: read\n  pull-requests: read\n(?!  )')
        self.assertNotRegex(text, r'(?m):\s*write\b')
        self.assertNotIn('secrets.', text)
        self.assertNotIn('id-token', text)
        self.assertNotIn('persist-credentials: true', text)
        self.assertIn('persist-credentials: false', text)
        self.assertNotIn('set -e', text)


if __name__ == '__main__':
    unittest.main()
