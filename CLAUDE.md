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

To see the website and check the rendered draft, commit first, because the
build reads each version from Git. The working draft comes from the local
`develop` branch, not from the branch that is checked out. The pull request
workflow therefore points `develop` at the merged result in its own checkout.
Do the same only in a separate clone.

```sh
grapharch build . --output output/grapharch
python tests/check_publication.py output/grapharch/site/spec/develop
```

[PROJECT-SITE.md](publication/PROJECT-SITE.md) describes the build, the
versions and their addresses.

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
