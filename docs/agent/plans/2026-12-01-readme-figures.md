# Plan: hold the figures on the public pages to their artifacts — 2026-12-01

## Context

The public pages carry about twenty numbers. One of them was checked: the test count, by
`verify_readme_regression_claim.py` against the TRX totals. The rest were prose — Ø20 at
150 mm, cover 30, thickness 220, depth 180, span 6000, 26 bars, the three area figures
5.46 / 2.55 / 8.01, `schemaVersion` 2.1.0, the report contract, SP 63.13330.2018,
`ru.sp63.2018.tables.v3`, the 25-million-pixel ceiling.

Each was checked by hand against
`examples/dxf/simple-slab/expected/input.result.json` and the constant in
`PngIsolineParser` before this plan was written. All of them agree today. That is the
point: nothing in the repository would have said so if they had not, and
`AGENTS.md` already asks for a golden diff to be explained in the pull request, which
only works if a drift is visible.

The pattern comes from `Mandat`, which keeps `evidence.json`, substitutes numbers into
its README through `<!--ev:key-->` markers, and carries a claims registry where every
number names the command that reproduces it.

The markers are not copied here, deliberately. `Mandat` is written in tables and bullets,
where a marker hides; these pages are written in prose — "the area figures are
`edgeDevelopmentAreaM2` 5.46" — and marker syntax through a sentence would cost more
readability than it buys. The principle is what transfers: a public number is checked
against its artifact, and a reader can find the command behind it. The mechanism here is
a checker rather than a generator, which also leaves the prose under a human's control.

## Changes

- `tools/ci/verify_readme_figures.py`. Reads fifteen figures out of the golden report and
  the parser constant, renders each the way each page writes it, and fails when a page
  disagrees. Both pages, every run. The Russian rendering is declared, not inferred: the
  decimal comma, and СП in Cyrillic where the report holds SP.
- `CLAIMS_REGISTRY.md`. Every figure, its source, its path, and the command that
  reproduces it, split into what is checked and what is only reproducible.
- One step in `ci.yml` beside the existing README check, and the same line in `AGENTS.md`,
  which `verify_agents_md.py` requires.
- Two short additions to both pages: that the figures are read from the run rather than
  typed, and what the supply-chain position now is — no advisory at high or above in the
  ML lane, no suppression list, ImageSharp held at 3.1.12 behind a paid patch.

The prose is otherwise untouched. The pages were rewritten deliberately across #219 and
#234 to #243, and this step has no reason to undo that.

## Acceptance

| check | result |
|---|---|
| `verify_readme_figures.py` on the tree | OK, 15 figures, both pages |
| the same on an unmodified copy | OK |
| copy with `zones[0].rebarCount` 26 → 27 | BLOCKED on both pages |
| copy with `underReinforcedAreaM2` 8.01 → 8.42 | BLOCKED on both pages, and in the Russian rendering 8,42 |
| copy with `MaxImagePixels` 25M → 50M | BLOCKED on both pages |
| `verify_agents_md.py` | matches 29 CI commands |
| actionlint 1.7.12 on the changed workflow | clean |

The negative cases matter more than the positive one. A checker that passes proves
nothing until it has been seen to fail for the right reason.

## Not in this step

Five figures stay reproducible but unchecked: 130, 40, 3885, 170 and 10 mm, the geometry
`tools/examples/render_plan.py` derives from the IFC and the verification cells. They
would join the checked tier if the renderer wrote its derived figures beside the SVG, the
way a run writes `*.verification.json`. The registry records them as the open edge rather
than leaving them to look checked.
