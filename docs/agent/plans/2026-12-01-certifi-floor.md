# Plan: floor certifi and close the last critical — 2026-12-01

## Context

After #245 the pillow rows are gone and `ml/requirements.locked.txt` scans to three rows:
two on certifi 2026.7.22, one of them the last critical in the lane
(GHSA-6q48-6c7w-9gw2), and one moderate on opentelemetry-api.

certifi is transitive — httpx and httpcore pull it — so it has no line of its own in
`requirements.in`. The file already has a section for exactly this case, "Floors for
transitive advisories. The hashed lock must not resolve below them", holding anyio,
starlette, idna, fsspec and setuptools. certifi belongs there.

## Why the lock is edited rather than regenerated

A full `pip-compile` run was tried first. It reaches 0 rows, but it re-resolves everything
against today's index and moves about twenty pins that nobody asked about, `onnxruntime`
1.31.0 to 1.32.0 and `fastapi` 0.162.0 to 0.165.0 among them. It also does not reproduce
this file: the header notes ("Pins are the CPython 3.11 manylinux resolution",
"numpy stays on 1.26") are gone, `--only-binary :all:` appears, and every pin gains a
`# via` block. 224 lines differ. So the current lock was not produced by the command in
its own header alone, and a regenerated file is not a drop-in replacement for it.

`pip-compile --upgrade-package certifi` narrows the pin change to certifi alone, which
confirms nothing else has to move. The edit below is that one pin, written in the style
the rest of the file already uses.

## Changes

- `requirements.in`: `certifi>=2026.11.20` in the transitive-floor section.
- `requirements.locked.txt`: the certifi block moves from 2026.7.22 to 2026.11.20, keeping
  both the wheel and the sdist digest, as every other entry in the file does.

Four lines. No other pin moves.

## Acceptance

The digests are from PyPI's JSON for certifi 2026.11.20 and were checked by installing
from them:

| check | result |
|---|---|
| `pip install --require-hashes` on the new block | installs certifi 2026.11.20 |
| the same with both digests replaced by zeros | exits 1, "THESE PACKAGES DO NOT MATCH THE HASHES" |
| osv-scanner over the edited lock | 1 row: opentelemetry-api, moderate |

That is down from 66 rows with 6 critical and 24 high when this started, and the lane now
carries no critical and no high.

`pytest tests -q` was not run here: the lane needs torch from the PyTorch CPU index and
the full stack with it. The `python-smoke` job installs the lock with `--require-hashes`
and runs those tests, so it is the gate for this change.

## Not in this step

The remaining moderate on opentelemetry-api. It arrives transitively and has no floor yet;
worth one line in the same section once the fixed version is confirmed.
