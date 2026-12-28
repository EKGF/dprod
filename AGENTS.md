# DPROD contributor guidance

DPROD (Data Product Ontology) extends DCAT with an ontology, SHACL shapes and
worked examples. The EKGF develops it as a proposed OMG standard.

## Workflow

- Read [CONTRIBUTING.md](CONTRIBUTING.md) for the issue, branch and ballot
  process. GitHub Issues is the only backlog: never add plans, status tables
  or issue lists to the repository.
- Open changes against `develop`. The `main` branch holds the 1.0 beta, which
  is still published from there.
- Write conventional commit messages with a scope, such as
  `fix(contracts): ...`. Say why the change was made.
- Every push to `develop` publishes <https://ekgf.org/dprod/>. When its checks
  pass, it also becomes the next patch release, with the Turtle files as assets.
  Merge only what is ready for both.

## Repository layout

| Path | Content |
| --- | --- |
| `ontology/dprod/` | The core ontology, shapes and profile |
| `dprod-contracts/` | The Data Contracts profile: ontology, shapes, examples and tests |
| `examples/` | Worked examples, one folder each |
| `publication/` | The specification text, project website, contexts and diagrams |
| `.grapharch/grapharch.ttl` | Selects what GraphArch publishes |
| `scripts/` | The JSON-LD context generator and the check of the deployed site |
| `tests/` | Tests of the core model, examples and publication |

## Validation

Use Python 3.13 and install `requirements.txt` in a virtual environment.
Another Python version can leave ODRL terms out of the JSON-LD contexts.
Run these checks from the repository root. They read the working tree and do
not need GraphArch.

```sh
python -B -m unittest discover -s tests
python -B -m unittest discover -s dprod-contracts/tests
python -B -m unittest discover -s publication/tests
python -B dprod-contracts/validate.py
git diff --check
```

## GraphArch

[GraphArch](https://github.com/EKGF/grapharch) turns the RDF and Markdown of
this repository into the website, the specification and its PDFs. It is the only
site generator here. See its [usage guides](https://ekgf.org/grapharch/usage/).

**Install and update.** Use the latest release, as both workflows do with
`EKGF/grapharch/.github/actions/grapharch@latest`. Do not pin a version.

```sh
brew install ekgf/tap/grapharch   # later: brew upgrade grapharch
```

**Preview while you write.** Run a local server. It rebuilds the site when a
file changes, which takes a few seconds, and reloads the open pages.

```sh
GITHUB_TOKEN="$(gh auth token)" grapharch serve . --open
```

The site is at <http://127.0.0.1:8770/>, with the working draft under
`spec/develop/`. Add `--port 0` when that port is taken. What you see depends on
what you edit:

- **Project website** (`publication/project-site/`): each save shows, without a
  commit.
- **Specification** (`publication/standards/`, the ontology, shapes and
  examples): the server shows the commit that the local `develop` branch points
  to, not your uncommitted work. In a separate clone, commit on your
  branch, run `git branch --force develop HEAD`, and then save any file or
  restart the server, because it does not notice a moved branch.

**Build and check.** Commit first, because the build reads each version from
Git. The working draft comes from the local `develop` branch, not from the
branch that is checked out. The pull request workflow therefore points
`develop` at the merged result in its own checkout. Do the same only in a
separate clone.

```sh
GITHUB_TOKEN="$(gh auth token)" grapharch build . --output output/grapharch
python tests/check_publication.py output/grapharch/site/spec/develop
```

The token lets GraphArch list the open pull requests for their previews. Read
the warnings that the build prints: it can succeed with quality issues, which
`output/grapharch/site/quality-issues.html` explains. Never commit `output/`.

**Configure.** GraphArch reads its settings from RDF, with terms of
`https://ekgf.org/ontology/grapharch#` (prefix `ga:`).

| File | Controls |
| --- | --- |
| `.grapharch/grapharch.ttl` | Which definitions to publish and which documents to leave out |
| `publication/definitions/develop.ttl` | The working draft, its PDFs and RDF files, and the list of versions |
| `publication/definitions/main.ttl` | The 1.0 beta |
| `publication/project-site.ttl` | The project website: pages, theme, header and footer |

**Fix problems in the right place.** Content and settings belong here. When
GraphArch itself renders something wrong or lacks a feature, open an issue in
[EKGF/grapharch](https://github.com/EKGF/grapharch/issues). Do not add scripts,
templates or style sheets here to work around it, and do not edit its output.

**Workflows.** `grapharch-publication-build.yml` builds each pull request and
never deploys. `grapharch.yml` builds `develop` and deploys it to GitHub Pages.
Keep their build inputs identical; a test checks this.
[PROJECT-SITE.md](publication/PROJECT-SITE.md) describes the versions and their
addresses.

## Making changes

- **Term or constraint**: change `dprod-ontology.ttl` and `dprod-shapes.ttl`
  in `ontology/dprod/` together, and keep their descriptions the same. Contract
  terms live in `dprod-contracts/`. Both use the draft namespace
  `https://ekgf.org/dprod/spec/develop/`.
- **JSON-LD contexts**: they follow from the ontology. After a change to it,
  run `python scripts/jsonld_contexts.py` and commit `publication/contexts/`.
  Never change `publication/contexts/1.0/`: those files are frozen.
- **Specification text**: edit `publication/standards/`. The HTML and PDF
  editions share the legal disclosure in `legal.html`. Keep the source
  references of imported text.
- **Project website**: edit `publication/project-site/`.
- **Example**: add a folder with a `README.md` under `examples/`, written
  against the simple context `dprod-simple.jsonld`, and list it in
  `examples/README.md`. The tests expand every example, and fail on a term that
  the context does not define.
- **New published file**: declare its collector and placement in
  `publication/definitions/develop.ttl`. Some tests count the examples and RDF
  files, so update those too. `publication/definitions/main.ttl` is for the
  1.0 beta.
- **New document that is not for the website**: add its path to
  `ga:excludeSourcePath` in `.grapharch/grapharch.ttl`.
- **Diagram**: edit the Typst source in `publication/diagrams/`, run
  `python publication/diagrams/render.py` and commit the SVG files. See the
  [standards guide](publication/standards/README.md#editing-the-diagrams).
- **Public address**: other sites use the existing ones. When a page or file
  moves, keep its old address with `ga:routeAlias`.
