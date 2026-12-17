# DPROD standards publication sources

`../definitions/develop.ttl` describes a source-owned **1.1 draft**, collected
from the `develop` branch; `../definitions/main.ttl` describes 1.0 beta from `main`. The community publication is
<https://ekgf.org/dprod/spec/develop/>. The official baseline remains OMG
[DPROD 1.0 beta 2](https://www.omg.org/spec/DPROD/1.0/Beta2/PDF), document
ptc/26-05-40. Neither this configuration nor its generated outputs establish
OMG approval of 1.1.

The authored fragments cover the abstract, publisher preface, scope,
conformance, normative references, terms, symbols, namespaces, model,
data contracts, vocabulary reference, and acknowledgements. The preface and
bibliography carry draft review notes. Confirm the bibliographic editions and
publisher text before release. Legal notices are collected from
[legal.html](legal.html) for the working draft and both PDF editions.
The 1.0 definition reads its disclosure directly from the historical source
on `main`. Only the disclosure is collected.

The configuration includes all eight core worked examples and seven contract
examples. Twelve examples have separate machine-readable source files; the
other three already contain their code in their README. Contract ontology,
profile, and constraint files are collected alongside the core RDF. GraphArch CI produces both draft
PDF editions from the exact repository commit being verified.

The specification and PDF profiles declare required section roles and
metadata. Their placements control the order; the generated reference groups
belong under the explicit `reference` placement. The companion website has its
own content selection. Marketing README material is not implicitly included in
the formal specification.

Four draft outputs are selected by the GraphArch showcase: the specification,
companion website, **EKGF community PDF** (`doc:pdf`, `pdf/ekgf-spec-dprod.pdf`)
and **OMG submission preview PDF** (`doc:omg-pdf`, `pdf/omg-submission-dprod.pdf`).
Both PDFs share the same scope, technical placements, ontology, shapes and
examples. Their source-owned status, preface and publishing authority differ;
community HTML uses the EKGF front matter. Both retain the existing legal text
and the same source revision in their closing provenance section. Neither
claims OMG approval or an assigned 1.1 document number. The specification header
links both editions explicitly.

The inactive `doc:release` target defines a stricter release profile. It is
deliberately blocked: the document identifier, release date, authoritative
version URL, and approval status must be supplied by the
publisher. Do not manufacture those values to make a build pass.

`migration-provenance.json` records the initial source revision and import
hashes, plus the Beta 2 comparison baseline. These hashes describe the import;
they do not freeze future edits. Imported fragment nodes also retain queryable
`dct:source` and `prov:wasDerivedFrom` references in the RDF configuration.


## CI artifacts

The pull request workflow builds the selected specifications and website
without deploying. The Pages workflow retains the publication bundles,
documentation graphs and build record. Both workflows check the generated
working draft for broken fragments, duplicate identifiers, legal notices
and vocabulary coverage. See [the build guide](../PROJECT-SITE.md).

## Editing the diagrams

The information model, data contract model and project site's Core Concepts
overview share [Typst and Fletcher sources](../diagrams/). Edit the relevant
`.typ` file and use `style.typ` for shared styles. From the repository root,
with Typst 0.15.1 and Arial installed, run

```sh
python publication/diagrams/render.py
python publication/diagrams/render.py --check
python -m unittest discover -s tests -p test_diagrams.py
```

Typst downloads Fletcher 0.6.0 on first use. The exporter uses Typst's label
positions to keep text selectable in the standalone SVGs. Commit the generated
SVGs alongside the sources. GraphArch reads the checked-in figures.
The model retains its published filename `assets/DPROD.drawio.svg`.
