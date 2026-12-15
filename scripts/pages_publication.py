"""Host metadata and artifact boundary for the independent GitHub Pages site."""
import publication_manifest as manifest


def hosting_configuration(config, profile):
    manifest.keys(profile, 'version platform')
    if profile['version'] != 1 or profile['platform'] != 'github-pages':
        raise ValueError('expected a GitHub Pages hosting profile')
    return manifest.validate(config)


def prepare_artifact(staging, mount):
    root = staging / 'deployment/static' / mount.lstrip('/')
    if not (root / 'index.html').is_file():
        raise ValueError('Pages artifact has no site index')
    if (root / 'CNAME').exists():
        raise ValueError('the independent Pages publication must not contain CNAME')
    (root / '.nojekyll').touch()
    return root
