# Claims registry

Every figure on [README.md](README.md) and [README.ru.md](README.ru.md), where it
comes from, and the command that reproduces it. A reader who doubts a number on the
public pages should be able to settle it here without reading the code.

Every figure on the pages is asserted against its artifact on every CI run. None is left
to a reader's trust, and none to a maintainer's memory.

The house slab has two sources of truth, both golden files of one run:
`examples/dxf/simple-slab/expected/input.result.json`, what the run reported, and
`examples/dxf/simple-slab/expected/input.plan.json`, what the plan renderer derives from
the IFC directrices. Both are written by
`tools/examples/generate_expected_outputs.sh`. The pages describe that run and nothing
else.

## Checked on every run

`python tools/ci/verify_readme_figures.py` reads each value out of its artifact,
renders it the way each page writes it, and fails if the page disagrees.
Twenty-two figures, both pages. The Russian page uses a decimal comma and spells the
design code in Cyrillic; both renderings are declared in the script rather than left to a
reader.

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
| Slab width | 4000 mm | golden report | `slab.boundingBox.height` |
| Pixel ceiling | 25 million | source constant | `PngIsolineParser.MaxImagePixels` |

These six are geometry no report field holds. The plan renderer reads them off the bar
axes in the IFC, which is why they are written to a file rather than left in the drawing:

| Figure | Value | Source | Path |
|---|---|---|---|
| Straight run starts | 130 mm | golden plan | `straightStartMm` |
| Straight run ends, from the far face | 130 mm | golden plan | `straightEndFromFarFaceMm` |
| Hook crown, from the face | 40 mm | golden plan | `hookApexFromFaceMm` |
| Last row | 3885 mm | golden plan | `lastRowMm` |
| Pitch to the row before it | 170 mm | golden plan | `lastRowPitchMm` |
| Hook rise above the axis | 180 mm | golden plan | `hookRiseMm` |
| Bar surface above the top face | 10 mm | golden plan | `barSurfaceAboveTopFaceMm` |

`input.plan.json` is byte-identical between runs, because it holds geometry and no
timing. That is why it is safe as a golden where the full report is not: a rerun of the
report moves `generatedAtUtc` and the stage durations, and nothing else.

Reproduce the artifacts themselves:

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

Redraw the plan, which rewrites the derived figures beside the SVG:

```bash
python tools/examples/render_plan.py examples/dxf/simple-slab/input out.svg
```

The renderer needs `input.reinforcement.ifc` and `input.verification.json`, which a run
writes beside the input and which are not committed. Run the CLI first, or use the
generator above, which does both in a work folder and keeps only the derived figures.

## Claims that are not figures

| Claim | Where it is kept honest |
|---|---|
| "473/473 tests passing" | `verify_readme_regression_claim.py`, against TRX totals |
| "synthetic fixtures, not a pilot and not a certificate" | stage statement; nothing in the tree contradicts it, and nothing yet supports a stronger one |
| Clause, code and test are traceable | [docs/NORMATIVE_TRACEABILITY.md](docs/NORMATIVE_TRACEABILITY.md) |
| Restore is locked; the ML lane installs with hashes | `--locked-mode` in CI; `pip install --require-hashes` in `python-smoke` |
| A release builds an SBOM and attests it | `release.yml`, `anchore/sbom-action` and `actions/attest-build-provenance` |
| No critical or high advisory in the ML lane | `tools/ci/check_python_vulnerabilities.py --threshold high` over an osv-scanner scan of `ml/requirements.locked.txt`, in the `python-smoke` job. Findings below the threshold are printed and kept as the `python-audit` artifact rather than hidden |
| ImageSharp stays at 3.1.12 | the reason, and what it would take to move, in [docs/agent/plans/2026-12-01-imagesharp-audit.md](docs/agent/plans/2026-12-01-imagesharp-audit.md) |
