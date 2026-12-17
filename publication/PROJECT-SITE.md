# DPROD project website

The five public project pages are authored in `project-site/*.md`; their
publication definition is `project-site.ttl`. GraphArch generates static HTML,
CSS and small navigation scripts. The content repo does not need JSX, React,
Tailwind, or a JavaScript application build to generate these pages.

## Build the publication

Use a clean checkout of a commit available on GitHub, with the Python
dependencies from `requirements.txt`. Set `GRAPHARCH` to the GraphArch binary
path. Set `VERSION` to its release number without the leading `v` and
`REVISION` to the full source commit reported by `grapharch --version`.
The following commands reproduce the pull request build without deploying.

```sh
python scripts/central_publications.py \
  --manifest publication/publications.json \
  --hosting-profile publication/github-pages.json \
  --grapharch "$GRAPHARCH" \
  --generator-version "$VERSION" \
  --generator-revision "$REVISION" \
  --skip-pull-request-previews \
  --output output/publication-build
python tests/check_publication.py output/publication-build/publications/develop
```

`publications.json` on the leading branch owns the selected refs, labels,
publication status and path prefixes. The leading branch is `develop`.
GitHub discovery needs read access to the selected sources. The document
renderer receives no discovery credential.

Every selected source is rebuilt using that one engine. The website, each
specification, its PDFs and its native data artifacts are assembled into one
portable static tree. A missing source definition, invalid branch, failed
render, path collision or failed assembly aborts the whole publication. Nothing
is deployed from a partial build, and no previous deployed directory is an input.

The EKGF project layout uses source-owned Markdown/frontmatter for section
composition. Branding and reusable rendering belong to GraphArch, not JSX,
React, Tailwind or project-specific templates in this repository.

## Source and parity

The initial content was transcribed from the current public project pages on
2 November 2026, backed by this repository's `site/src/app/` pages (source revision
`1979af85577492a1e022f30fbe1b010c837d5b29`). Page text, links, lists and code
examples are retained. JSON and citation fences have explicit language metadata;
timeline status/date separators and the community contact link are normalized.

The source-owned pages include home, why, concepts, adopt and roadmap. The
central build resolves selected branch and PR heads once, records their exact
SHAs, and contributes a publication inventory to the website's graph. The
specification-version page links to local directories in this assembled site.
Main is **DPROD 1.0 beta**; develop and PRs are explicitly unstandardized drafts.
No approval status is inferred from a Git branch name.

The manifest selects main and develop and currently includes open human PRs
from this repository, excluding dependabot branches and forks. PR numbers give
stable collision-free paths such as `spec/pr-234/`. Explicit long-lived branches
can be added to `publications`; sources lacking publication definitions need
tracked publication-only maintenance, not a fallback to develop content.

Frontmatter descriptions retain the current project's search descriptions. The
website's public base URL is hosting configuration, not website source: the
orchestrator supplies the target's `ga:thisVersion` from `canonical_url` in
`publications.json` (`https://ekgf.org/dprod/`) or in the selected hosting profile,
and rejects website definitions that declare one. GraphArch generates
canonical/Open Graph metadata, a sitemap and robots file from it.
The website definitions also declare the stable production location,
`https://ekgf.org/dprod/`, as `ga:latestVersion`. GraphArch renders every link
beneath either location relative to its page, so the Pages mirror and previews
never send readers to ekgf.org; `scripts/verify_publication_site.py` rejects a
deployed page that links its own site absolutely.

Each version's label, status badge, description, icon and tone come from
`publications.json`; pull-request previews take theirs from the `pull_requests`
template, which may use `{branch}`, `{number}` and `{title}`. GraphArch holds no
status vocabulary.

## Workflow and provenance

`.github/workflows/grapharch.yml` is GraphArch's only deployment. It runs
the orchestrator from trusted `develop`, including when another ref triggered
it. It runs on develop pushes, PR lifecycle events, completion of existing
source-validation workflows, manual requests and an hourly refresh. Selected
source branches are read as Git blobs; their build scripts, Python, JavaScript
and dependency manifests are never run. A separate deployment job receives the
Pages write permission and deployment token only after a complete assembly
artifact exists, and publishes it before checking out any code. Fork PRs are
not published by the current manifest.

The build retains each source's exported documentation KG and target manifests,
plus a `publication-build.json` recording the source SHAs, leading configuration
SHA, selected generator revision and executable checksum. Resource serialization
uses the trusted leading-branch serializer with each source's ontology namespace;
it does not fetch ontology imports. Original RDF files are retained byte for
byte alongside derived JSON-LD/RDF/XML forms.

Each build renders all selected sources with the same GraphArch release.
Historical source semantics are not rewritten or renamed. Rebuilds produce a
new build record; this workflow does not claim byte-identical historical HTML or
that a freshly generated old-source publication is an approved new standard.

## Hosting and migration boundary

GraphArch's `package-site` (hosting configuration version 2, platform
`github-pages`) writes the package to `deployment/static/`, the tree that GitHub
Pages serves. Pages serves files only, so the package has no route table or file
aliases. Custom mounts belong in the manifest and must agree with the canonical
base URL.

The `/dprod/` mount matches the EKGF website proxy. `/dprod/spec/` selects develop;
`/dprod/spec/main/` selects 1.0 beta and `/dprod/spec/develop/` selects the current
working draft. Stable entry URLs open each bundle's `specification/` target,
keeping target-relative PDF and asset links intact. `/dprod/spec/archive/1.0/`
is retained as an alias for the main-source build; it is no longer described as
a frozen approved release. Each contracts profile is published as
`contracts/profile/index.ttl` in its specification bundle.
Selected PR directories are fully included locally, with no remote deployment
redirects. Closing a PR removes it from the next assembled site's inventory.

CI deploys the site to GitHub Pages; GraphArch never deploys to a production host
itself. The ekgf.org apex is published by `EKGF/ekgf.github.io`, which serves
this repository's Pages site under `/dprod/`. The former Next.js publication
(`site/`) and its Vercel integration have been retired. Root-domain sitemap
integration and the branded 404 page remain separate work.

## GitHub Pages artifact

`github-pages.json` supplies hosting metadata. The Pages upload contains
the contents of the mounted `static/dprod` directory. GitHub supplies
`/dprod/` and the public canonical URL stays `https://ekgf.org/dprod/`.
The artifact includes `.nojekyll` and excludes `CNAME`.

Pages cannot apply the package's route table (response headers, file aliases). RDF
artifacts remain available through their explicit `.ttl`, `.jsonld`, and `.rdf`
URLs. Canonical profile IRIs still identify the original published RDF resources.
The workflow verifies the deployed configuration revision and all selected
specification routes before succeeding.

Every publication is built with `publication build-revision`. Its GraphArch
definitions come from this controlling develop checkout:
`publication/definitions/develop.ttl` for develop and pull-request previews,
`publication/definitions/main.ttl` for main (1.0 beta). The designated branch or
pull-request commit supplies only content. The build supplies each bundle's
deployment URL (`--publication-url`), from which every target's
`ga:thisVersion` derives, and its edition (`--edition`): `default` for develop,
the repository's default branch, the branch slug for other designated branches
such as `main`, and `pr-<number>` for previews. PDF editions are named
`<authority>-<document type>-<document>[-<edition>].pdf`, for example
`pdf/ekgf-spec-dprod.pdf` on develop and `pdf/ekgf-spec-dprod-main.pdf` on main.
Metadata rows link the PDF editions by target IRI, so the links follow the
edition's file names.

### Published generator binary

The Pages and pull request workflows install the latest verified GraphArch
release using `EKGF/grapharch/.github/actions/grapharch@latest`. The build
checks the executable's reported version and source revision against
the action outputs. The public build record retains the version, source
commit and executable hash.
