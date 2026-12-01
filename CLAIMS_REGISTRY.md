# Claims registry

Every figure on [README.md](README.md) and [README.ru.md](README.ru.md), where it
comes from, and the command that reproduces it. A reader who doubts a number on the
public pages should be able to settle it here without reading the code.

Two tiers. **Checked** figures are asserted against their artifact on every CI run, so
they cannot drift from the run they describe. **Reproduced** figures are not asserted
yet; the command that regenerates them is named instead.

The source of truth for the house slab is the golden report of one run,
`examples/dxf/simple-slab/expected/input.result.json`. The pages describe that run and
nothing else.

## Checked on every run

`python tools/ci/verify_readme_figures.py` reads each value out of the artifact,
renders it the way each page writes it, and fails if the page disagrees. Fifteen
figures, both pages. The Russian page uses a decimal comma and spells the design code
in Cyrillic; both renderings are declared in the script rather than left to a reader.

| Figure | Value | Source | Path |
|---|---|---|---|
| Bar diameter | Ø20 | golden report | `zones[0].diameterMm` |
| Spacing | 150 mm | golden report | `zones[0].spacingMm` |
| Slab thickness | 220 mm | golden report | `slab.thicknessMm` |
| Cover | 30 mm | golden report | `slab.coverMm` |
| Effective depth | 180 mm | golden report | `slab.effectiveDepthMm` |
| Span | 6000 mm | golden report | `slab.boundingBox.width` |
| Bars | 26 | golden report | `zones[0].rebarCount` |
| Anchorage-reach area | 5.46 m² | golden report | `verification.edgeDevelopmentAreaM2` |
| Unreached area | 2.55 m² | golden report | `verification.realDeficitAreaM2` |
| Under-reinforced area | 8.01 m² | golden report | `verification.underReinforcedAreaM2` |
| Report schema | 2.1.0 | golden report | `schemaVersion` |
| Report contract | `OpenRebar.reinforcement.report.v2` | golden report | `contractId` |
| Design code | SP 63.13330.2018 | golden report | `normativeProfile.designCode` |
| Tables version | `ru.sp63.2018.tables.v3` | golden report | `normativeProfile.tablesVersion` |
| Pixel ceiling | 25 million | source constant | `PngIsolineParser.MaxImagePixels` |

Reproduce the artifact itself:

```bash
tools/examples/generate_expected_outputs.sh
```

```bash
python tools/ci/verify_readme_figures.py
```

The test count is held separately, against the TRX totals the test job writes, because
it comes from a run rather than from a file in the tree:

```bash
python tools/ci/verify_readme_regression_claim.py
```

## Reproduced, not yet checked

These are geometry the plan renderer derives from the IFC and the verification cells.
They are reproducible on demand but not asserted, because the renderer is the only
thing that computes them and it is not a CI gate.

| Figure | Value | Reproduce with |
|---|---|---|
| Straight bar stops short of a free face | 130 mm | `python tools/examples/render_plan.py examples/dxf/simple-slab/input out.svg` |
| Hook crown on the cover line | 40 mm | the same command |
| Last row position | 3885 mm | the same command |
| Gap to the row before it | 170 mm | the same command |
| Bar surface crosses the top face | 10 mm | the same command |
| Slab width | 4000 mm | `slab.boundingBox.height` in the golden report |

Worth closing: the first five would move to the checked tier if the renderer wrote its
derived figures beside the SVG, the way the run writes `*.verification.json`. Then the
page would have no unasserted number on it.

## Claims that are not figures

| Claim | Where it is kept honest |
|---|---|
| "473/473 tests passing" | `verify_readme_regression_claim.py`, against TRX totals |
| "synthetic fixtures, not a pilot and not a certificate" | stage statement; nothing in the tree contradicts it, and nothing yet supports a stronger one |
| Clause, code and test are traceable | [docs/NORMATIVE_TRACEABILITY.md](docs/NORMATIVE_TRACEABILITY.md) |
| Restore is locked; the ML lane installs with hashes | `--locked-mode` in CI; `pip install --require-hashes` in `python-smoke` |
| A release builds an SBOM and attests it | `release.yml`, `anchore/sbom-action` and `actions/attest-build-provenance` |
| No critical or high advisory in the ML lane | osv-scanner over `ml/requirements.locked.txt`; see [docs/agent/plans/2026-12-01-drop-stale-osv-suppressions.md](docs/agent/plans/2026-12-01-drop-stale-osv-suppressions.md) |
| ImageSharp stays at 3.1.12 | the reason, and what it would take to move, in [docs/agent/plans/2026-12-01-imagesharp-audit.md](docs/agent/plans/2026-12-01-imagesharp-audit.md) |
