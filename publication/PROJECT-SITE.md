# DPROD project website

GraphArch builds <https://ekgf.org/dprod/>: the project website, and the
specification in its versions. Build it locally with the
[GraphArch CLI](https://ekgf.org/grapharch/):

```sh
grapharch build . --output output/grapharch
```

The website is then in `output/grapharch/site/`. GraphArch lists the open pull
requests, so an offline build has no previews and ends with an error. The build
reads the content of each version from Git, so commit changes first. Then check
the working draft for broken fragments, legal notices and vocabulary coverage:

```sh
python tests/check_publication.py output/grapharch/site/spec/develop
```

## What is published

| Source | Published |
| --- | --- |
| `project-site/*.md`, defined in `project-site.ttl` | The home page, why, concepts, adopt and roadmap |
| `definitions/develop.ttl` | The specification and its PDFs, RDF files and versions |
| `definitions/main.ttl` | The specification of the frozen 1.0 beta, on `main` |
| `contexts/` | The JSON-LD contexts, unchanged |
| `../.grapharch/grapharch.ttl` | Selects these definitions, and leaves the other documents of the repository out of the website |

The website is plain HTML and CSS made from Markdown. Branding and reusable
rendering belong to GraphArch, not to templates in this repository.

## Versions

`definitions/develop.ttl` declares the versions with `ga:contentRevision`, each
with its title, status, description and icon:

| Address | Content |
| --- | --- |
| `spec/develop/` | The working draft on `develop` |
| `spec/main/` | DPROD 1.0 beta, on `main` |
| `spec/pr-<number>/` | Each open pull request, except those of forks and bots |
| `spec/` | Leads to `spec/develop/` |
| `spec/archive/1.0/` | Leads to `spec/main/` |
| `spec-versions/` | The list of versions |

The definitions always come from the commit that is built. A version only gives
the content, which GraphArch reads from Git without running any of its code. No
approval status is inferred from the name of a branch.

## Addresses that others use

`ga:routeAlias` in the definitions keeps the addresses that other repositories
and documents use. A page there leads to the published page; an RDF file, a
context or an image is a copy. The profile IRIs have their RDF at
`profile/index.ttl` and `contracts/profile/index.ttl` of a version.

After a deployment, `scripts/verify_publication_site.py` requests these
addresses. Add an address there when others start to use it.

## JSON-LD contexts

`contexts/dprod-context.jsonld` and `contexts/dprod-simple.jsonld` follow from
the ontology. Write them again when it changes, with Python 3.13:

```sh
python scripts/jsonld_contexts.py
```

A test fails when they no longer match. The files in `contexts/1.0/` are those of
the 1.0 beta. They are frozen: never change them.

## Workflows

`.github/workflows/grapharch.yml` builds `develop` and deploys it to GitHub
Pages: on a push to `develop`, when a pull request changes, and every hour. Only
the deployment job can write to Pages. `grapharch-publication-build.yml` makes
the same build for a pull request and never deploys. Both use the latest
GraphArch release. The documentation graph of each deployed build is kept as an
artifact of the run.
