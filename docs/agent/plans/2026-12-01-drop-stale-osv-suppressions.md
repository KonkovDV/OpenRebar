# Plan: drop the OSV suppressions the fixes made obsolete — 2026-12-01

## Context

`ml/osv-scanner.toml` held 164 `IgnoredVulns` rows, 93 GHSA and 71 PYSEC. All 164 carried
the same sentence, "Temporary suppression while migrating and validating ML dependency
stack", and the same expiry, `ignoreUntil = 2026-12-31`. The header called them OSV
false-positives.

They were not false-positives. The pillow rows named a range of `< 13.0.0` against a
12.3.0 pin, and the same held for the certifi and setuptools rows. #245, #247, #255, #257
and #267 moved those pins, so the advisories no longer apply.

Measured against the lock on `main` after those merges, with the suppression file out of
scope: osv-scanner 2.7.1 reports **one** row, `GHSA-mf5v-w3w3-f6cg` / `CVE-2026-126360`
on opentelemetry-api, moderate. Intersecting the 164 suppressed ids with the ids still
live gives the empty set. Not one row in the file suppresses anything, and the one row
that is live was never in it.

So the file is no longer a record of accepted risk. It is a record of risk that was
accepted and then fixed, and it reads from outside as 164 unreviewed blanket suppressions
with a single copy-pasted justification — worse for anyone auditing this repository than
having no file.

## Changes

- Delete `ml/osv-scanner.toml`.

Nothing else. No pin moves, and no scanner behaviour changes, because nothing in this
repository invokes osv-scanner.

## Acceptance

| check | result |
|---|---|
| suppressed ids in the file | 164 |
| ids still live on the current lock | 1 (opentelemetry-api, moderate) |
| intersection | empty |
| critical or high on the lock | none |

## Not in this step, and why

The file rotted because nothing read it. `osv-scanner` appears in no workflow, script or
tool here, so the list could expire, and did, without anything noticing. The lane that
needs the gate is the one that ships: `release.yml` already emits an SPDX SBOM over the
published CLI archive and attests it, and that artifact — not this developer-only lane —
is what a buyer runs.

A scanner step is not added here for a specific reason. This repository pins its tools by
digest, as `lint-workflows` does for actionlint 1.7.12, and the v2.7.1 release of
osv-scanner publishes no checksums file that could be reached from here. Two independent
downloads of `osv-scanner_linux_amd64` agree on
`fb7dab19a8bd9bbe5c3189f09d4b7ee1820c9553a23bac202648a56efd2f6ee8`, which is weaker
provenance than the pin beside it deserves. Whoever adds the step should take the digest
from the release's own checksums.

Shape worth adding once that digest is in hand:

- gate the release on the SBOM of the published archive, failing at high and above;
- report, without gating, on `ml/requirements.locked.txt`, so a developer dependency can
  never turn a release red and therefore never create pressure for another blanket file;
- for anything that stays, write why in a form that can be checked rather than a date.
  OpenVEX has the justifications this lane needs — `component_not_present` for everything
  absent from the archive, `vulnerable_code_not_in_execute_path` where the code is present
  and unreachable — and it is signed outside itself, in-toto, next to the provenance
  attestation this repository already produces.
