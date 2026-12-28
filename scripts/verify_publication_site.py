"""Verify over HTTP that the deployed site has every address that others use."""
import argparse
from html.parser import HTMLParser
import re
from urllib.parse import urljoin, urlsplit
import urllib.request

PRODUCTION = 'https://ekgf.org/dprod/'
WEBSITE = ['', 'why/', 'concepts/', 'adopt/', 'roadmap/', 'spec-versions/']
# What each version has at its own address, and develop at spec/ too.
VERSION = ['', 'specification/', 'dprod.ttl', 'dprod.jsonld', 'dprod.rdf',
           'dprod-shapes.ttl', 'dprod-all.ttl', 'dprod-context.jsonld', 'dprod-simple.jsonld']
DRAFT = ['profile/index.ttl', 'contracts/profile/index.ttl', 'dprod-contracts.ttl',
         'pdf/ekgf-spec-dprod.pdf', 'assets/DPROD.drawio.svg']
RELEASE = ['pdf/ekgf-spec-dprod-main.pdf']
ROUTES = (
    WEBSITE + ['ekgf-dprod.pdf', 'dprod.ttl', 'dprod.jsonld']
    + [f'spec/{version}{path}' for version in ('', 'develop/') for path in VERSION + DRAFT]
    + [f'spec/{version}{path}' for version in ('main/', 'archive/1.0/') for path in VERSION + RELEASE])


class Links(HTMLParser):
    """Collect navigable hrefs; canonical metadata links are not navigation."""

    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'href' in attrs and not (tag == 'link' and attrs.get('rel') in ('canonical', 'alternate')):
            self.hrefs.append(attrs['href'])


class DeployedSite:
    def __init__(self, base_url):
        self.base_url = base_url
        self.prefixes = (PRODUCTION, base_url, urlsplit(base_url).path)

    def fetch(self, route):
        with urllib.request.urlopen(urljoin(self.base_url, route), timeout=60) as response:
            if response.status != 200:
                raise ValueError(f'HTTP {response.status}: {route}')
            body = response.read()
        if not body:
            raise ValueError(f'empty publication route: {route}')
        return body

    def absolute_internal_links(self, html):
        """Links that name a website location or the host mount instead of being relative."""
        parser = Links()
        parser.feed(html)
        return sorted({href for href in parser.hrefs if href.startswith(self.prefixes)})

    def verify(self, revision):
        provenance = self.fetch('provenance.html').decode('utf-8')
        if revision not in re.findall(r'\b[0-9a-f]{40}\b', provenance):
            raise ValueError(f'the site was not built from {revision}')
        for route in ROUTES:
            body = self.fetch(route)
            if route in WEBSITE:
                found = self.absolute_internal_links(body.decode('utf-8'))
                if found:
                    raise ValueError(f'{route or "/"} links its own site absolutely: {found}')
            print('Verified ' + (route or '/'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', required=True, help='the address of the website, ending in a slash')
    parser.add_argument('--revision', required=True, help='the commit that the site was built from')
    args = parser.parse_args()
    DeployedSite(args.base_url).verify(args.revision)
