"""The Pages review publication is independent and keeps the project prefix once."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))


class PagesPublicationTests(unittest.TestCase):
    def test_pages_profile_preserves_the_public_canonical_url(self):
        from pages_publication import hosting_configuration
        config = json.loads((ROOT / 'publication/publications.json').read_text())
        profile = json.loads((ROOT / 'publication/github-pages.json').read_text())
        hosted = hosting_configuration(config, profile)
        self.assertEqual(hosted['canonical_url'], 'https://ekgf.org/dprod/')
        self.assertEqual(hosted['mount'], '/dprod')
        self.assertEqual(config['canonical_url'], 'https://ekgf.org/dprod/')

    def test_pages_artifact_is_mounted_contents_not_a_second_dprod_directory(self):
        from pages_publication import prepare_artifact
        with tempfile.TemporaryDirectory() as temporary:
            stage = Path(temporary)
            root = stage / 'deployment/static/dprod'
            root.mkdir(parents=True)
            (root / 'index.html').write_text('site')
            self.assertEqual(prepare_artifact(stage, '/dprod'), root)
            self.assertTrue((root / '.nojekyll').is_file())
            (root / 'CNAME').write_text('ekgf.org')
            with self.assertRaises(ValueError):
                prepare_artifact(stage, '/dprod')

    def test_pages_workflow_uses_grapharch_action_and_no_vercel_credentials(self):
        workflow = (ROOT / '.github/workflows/grapharch-pages.yml').read_text()
        self.assertRegex(workflow, r'uses: EKGF/grapharch/.github/actions/grapharch@latest')
        self.assertIn('--generator-revision "${{ steps.grapharch.outputs.revision }}"', workflow)
        self.assertIn('--generator-version "${{ steps.grapharch.outputs.version }}"', workflow)
        self.assertNotIn('.vercel', workflow)
        self.assertNotIn('source-revision:', workflow)
        self.assertIn('actions/upload-pages-artifact@', workflow)
        self.assertIn('actions/deploy-pages@', workflow)
        self.assertIn('static/dprod', workflow)
        self.assertIn('ref: develop', workflow)
        self.assertNotIn('VERCEL', workflow)
        self.assertNotIn('set -e', workflow)


if __name__ == '__main__':
    unittest.main()
