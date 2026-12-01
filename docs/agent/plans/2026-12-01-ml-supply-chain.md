# Plan: raise the Pillow ceiling and gate the lane that ships — 2026-12-01

## Context

GitHub reports 58 open alerts on `main`: 6 critical, 32 high, 19 moderate, 1 low.
`CHANGELOG.md` recorded 10 on 18 October, all ImageSharp. The growth is not ImageSharp.

`dotnet list package --include-transitive --vulnerable` returns exactly one package:
ImageSharp 3.1.12, high, GHSA-v76p-62qx-wwq2, handled in the sibling plan. Everything
else is the Python lane.

Scanning `ml/requirements.locked.txt` with osv-scanner 2.7.1, outside this tree so the
local `osv-scanner.toml` does not apply, gives **66 vulnerabilities**: 6 critical,
24 high, 15 moderate, 1 low, 20 unrated. They sit in four packages:

| package | pinned | vulnerabilities |
|---|---|---|
| pillow | 12.3.0 | 62 (5 critical, 24 high) |
| certifi | 2026.7.22 | 2 (1 critical, GHSA-6q48-6c7w-9gw2) |
| opentelemetry-api | — | 1 |
| setuptools | 84.0.0 | 1 |

The pillow rows are not scanner noise. PYSEC-2026-4326 and its neighbours carry the
range `>= 0, < 13.0.0`; the pin is 12.3.0, so they apply. Every one of them is fixed in
**13.0.0**, which is the current release on PyPI.

The cause is one line in `requirements.in`:

```
Pillow>=12.3,<13
```

The ceiling was conservative when it was written. Pillow then shipped the fixes in a
major release, on the far side of that ceiling, so the pin became the thing holding the
advisories open. The same shape is worth a look on `numpy>=1.26,<2.0`, which has been a
major version behind since 2024.

Two further facts matter more than the counts.

**The suppressions are not load-bearing.** `ml/osv-scanner.toml` holds **164** entries,
93 GHSA and 71 PYSEC. All 164 carry the same sentence, "Temporary suppression while
migrating and validating ML dependency stack", and all 164 expire on the same day,
`ignoreUntil = 2026-12-31`. Nothing reads the file: `osv-scanner` is not invoked in any
workflow, script or tool in this repository. The header calls the rows OSV
false-positives, and for pillow that is not what they are.

**None of it ships.** `release.yml` publishes `dotnet publish src/OpenRebar.Cli` as a
zip, with an SPDX SBOM over that output and `attest-build-provenance` over the archive.
The Python lane is a developer and CI concern: `IImageSegmentationService` is an optional
constructor argument that defaults to null, `--ml-url` is off unless passed, the help
text reads "Default: exact legend color match", and the service answers over HTTP in its
own process. So the shipped artifact contains none of the 66.

## Changes

Three steps, in order. The first is the fix; the other two stop the next one recurring.

1. **Raise the ceiling.** `Pillow>=13.0,<14`, and add `certifi>=2026.11.20` beside the
   existing transitive floors. Regenerate the hashed lock with the command recorded at
   the top of `requirements.in`, on the 3.12 interpreter that produced the current file.
   This must run here rather than anywhere else: the lock is installed with
   `--require-hashes`, so a lock produced on another interpreter or from an interrupted
   download is not interchangeable with one this project generated.

2. **Gate the lane that ships; report on the lane that does not.** The release gate
   belongs on the published artifact, which is what a buyer runs: scan the SPDX SBOM
   that `release.yml` already produces, and fail the release on high or above. The
   Python lane gets its own non-gating job that prints its findings. Splitting the two
   removes the pressure that produced a 164-row suppression file, because a developer
   dependency can no longer turn the release red.

3. **Replace the blanket ignore with per-row statements.** For what remains after step 1,
   say why in a form an auditor can check, rather than a date. OpenVEX defines the
   justifications this situation needs: `component_not_present` for anything absent from
   the published archive, and `vulnerable_code_not_in_execute_path` where the code is
   present but unreachable. The document is signed outside itself — in-toto, next to the
   provenance attestation this repository already emits — and a `not_affected` row is a
   claim that has to carry its evidence, so each one names the workflow step or the call
   site that supports it. Prune `osv-scanner.toml` to the rows that genuinely need a
   time-boxed ignore, and correct the header: for pillow the rows were real.

## Acceptance

`osv-scanner` over `ml/requirements.locked.txt`, with no suppression file in scope,
reports no critical and no high rows. The published archive's SBOM scan is clean at high
and above. The ML job runs and reports without gating. Every remaining suppression names
a reason specific to its row, and the VEX document covers the rest with a justification
and the evidence for it. The ML lane's own tests still pass.

## Not in this step

Whether to move `numpy` to 2.x. It is a wider change than a ceiling bump: `torch`,
`scikit-image` and `onnxruntime` all have an opinion, and the ML tests have to be run
against it rather than reasoned about.
