# Publishing DPROD with GraphArch

The [project site and build guide](PROJECT-SITE.md) describes how the website,
specifications, PDFs and data downloads are assembled for GitHub Pages.
The [standards guide](standards/README.md) covers the draft content and editions.
`definitions/develop.ttl` declares the versions. Each version has its own
collector and target definitions under `definitions/`.

## Check a working tree

From the repository root, install `requirements.txt` in a Python 3.13 virtual
environment and run the same source checks as the `spec-build` job.

```sh
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s dprod-contracts/tests -v
python -B -m unittest discover -s publication/tests -v
python -B dprod-contracts/validate.py
git diff --check
```

The prefixed and simple JSON-LD contexts in `contexts/` follow from the ontology.
Write them again with `python scripts/jsonld_contexts.py` when it changes; a test
fails when they are outdated. The specification examples in `standards/`
and the files under `examples/` are validated with those contexts locally.

## GraphArch documentation preview

`grapharch.ttl` declares the HTML reference, companion guide and PDF preview,
and the repository-relative inputs used to build them. It reuses the registered
EKGF authority identity and labels the result as a documentation preview. The
ontology header supplies its title, description, license and publication date.

The preview reads the native ontology and shapes, the repository README and the
existing dataset-schema example. RDF hints supply their website titles and
routes without changing or duplicating their Markdown bodies. `abstract.md` and `status.md`
are authored preview fragments.

The GraphArch showcase fetches `EKGF/dprod` on `develop` into a bare Git cache,
resolves one commit per build, and collects all these inputs from that same tree.
It does not use copied ontology or narrative files from the GraphArch repository.
Git commit and per-file blob provenance are retained in the documentation KG;
renderers use only the pinned KG.
