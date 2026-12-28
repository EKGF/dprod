# DPROD contributor guidance

DPROD extends DCAT with an ontology, SHACL shapes and worked examples.
Read [CONTRIBUTING.md](CONTRIBUTING.md) for the branch and ballot process.
Open changes against `develop`. The `main` branch supplies the historical
1.0 beta content.

## Validation

Use Python 3.13 and install `requirements.txt` in a virtual environment.
Run these checks from the repository root.

```sh
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s dprod-contracts/tests -v
python -B -m unittest discover -s publication/tests -v
python -B dprod-contracts/validate.py
git diff --check
```

## Publication sources

- Change core terms and constraints in `ontology/dprod/dprod-ontology.ttl`
  and `ontology/dprod/dprod-shapes.ttl`. The draft namespace is
  `https://ekgf.org/dprod/spec/develop/`. Contract terms share that namespace
  and live with their shapes and profile declaration in `dprod-contracts/`.
- Edit specification prose and worked models in `publication/standards/`.
  The HTML and PDF editions share the legal disclosure in `legal.html`.
  Edit project pages separately in `publication/project-site/`.
- Register new inputs and their placements in `publication/definitions/develop.ttl`.
  The historical edition uses `publication/definitions/main.ttl` and sources
  from `main`. Keep the original source references for imported prose.
- Examples under `examples/` use the simple JSON-LD context. The two contexts
  in `publication/contexts/` follow from the ontology. Run
  `python scripts/jsonld_contexts.py` with Python 3.13 when it changes.
  Never change the frozen contexts in `publication/contexts/1.0/`.
  Tests expand the standalone and embedded examples using local contexts.
- Regenerate the diagrams with `python publication/diagrams/render.py` (Typst and Fletcher; see `publication/standards/README.md`)
  from the repository root.

[GraphArch publication](publication/PROJECT-SITE.md) describes the full build.
It reads the content of each version from Git, so commit changes first. The source
validation suite can run against a working tree without building the website.
