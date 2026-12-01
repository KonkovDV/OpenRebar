# Plan: close the last five unchecked figures — 2026-12-01

## Context

#269 put fifteen of the figures on the public pages under
`tools/ci/verify_readme_figures.py` and recorded the rest as an open edge: 130, 40, 3885,
170 and 10 mm, the geometry `tools/examples/render_plan.py` derives from the IFC. Its own
note said they would join the checked tier if the renderer wrote its derived figures
beside the SVG. This does that.

The figures are real and exact. Reading the directrix of the first bar out of a run:

```
x= 130.0  z= 220.0   crown, at the top face
x=  40.0  z= 130.0   apex, 40 mm from the face
x= 130.0  z=  40.0   straight run starts, axis at cover + d/2
x=5870.0  z=  40.0   straight run ends, 130 mm from the far face
x=5960.0  z= 130.0
x=5870.0  z= 220.0
```

So 130 is where the straight run begins and ends, 40 is the closest the axis comes to a
face, 180 is the rise from the axis to the top face, and 10 is the bar surface past it:
220 + 20/2 − 220. The last row and its pitch come from the row positions, 3885 and 170.
Every number the pages quote was already in the file; nothing computed it twice.

## Why a golden file and not a report field

A field on `*.result.json` would need a schema bump, and these are not results — they are
what a reader of the drawing can measure. A committed IFC was the other option, and the
repository already decided against it: `ExampleArtifactHashTests` hashes the IFC instead
of keeping it, because it is large and path-dependent enough to need `NormalizeIfc`.

`input.plan.json` is small, is pure geometry, and is byte-identical between runs — checked
by running the generator twice and diffing. That is what makes it safe as a golden where
the full report is not: a rerun of the report moves `generatedAtUtc` and the seven stage
durations and nothing else, so committing it would be committing wall-clock noise.

## Changes

- `render_plan.py` gains `bar_directrices`, which keeps z, and `derived_figures`, which
  reads the eleven figures off the axes. `bar_paths` becomes a projection of the former
  rather than a second copy of the extraction.
- The renderer writes `<run>.plan.json` beside the SVG.
- Both generators run the renderer in the work folder and keep only that file. The IFC and
  the verification cells stay where they were, uncommitted.
- `verify_readme_figures.py` reads it, and also picks up the slab width, which was
  reproducible from the report but not asserted. Fifteen figures becomes twenty-two.
- `CLAIMS_REGISTRY.md` loses its "reproduced, not yet checked" tier, because it is empty.
- One sentence on each page says the plan file exists, and the counts are corrected.

## Acceptance

| check | result |
|---|---|
| derived figures against the pages | all eleven agree, by hand, before the checker was written |
| `verify_readme_figures.py` | OK, 22 figures, both pages |
| the generator run twice, `input.plan.json` diffed | byte-identical |
| `input.result.json` after a rerun | only `generatedAtUtc`, `errors[0].occurredAtUtc` and seven `stages[].durationMs` move, so it is left alone |
| `verify_agents_md.py` | matches 29 CI commands |

Perturbing the golden plan file, on copies outside the tree:

| perturbation | result |
|---|---|
| `lastRowMm` 3885 → 3900 | BLOCKED, 4 figures — the pitch claim is anchored on the row position, so both fail together |
| `lastRowPitchMm` 170 → 160 | BLOCKED on both pages |
| `straightStartMm` 130 → 140 | BLOCKED on both pages |
| `hookRiseMm` 180 → 200 | BLOCKED on both pages |
| `barSurfaceAboveTopFaceMm` 10 → 15 | BLOCKED on both pages |
| `hookApexFromFaceMm` 40 → 45 | BLOCKED on both pages |

## What is left

Nothing on the pages. No figure there is unasserted now, and
`CLAIMS_REGISTRY.md` carries the non-numeric claims with the gate or document that keeps
each honest. The PNG example gets the same plan file, and the two agree, which is a
free check that the same slab read from a calibrated raster lands on the same geometry.
