# Plan: take the four NuGet bumps and rewrite the locks — 2026-12-01

## Context

Four Dependabot pull requests are open against the current tree and none of them
restores: #249 and #250 (System.Text.Json 10.0.13 to 10.0.14), #253 (Highs.Native 1.14.0
to 1.15.1) and #254 (Xbim.Essentials 6.0.587 to 6.1.605). Applied onto `main`, each fails
`--locked-mode` the same way:

```
NU1004: The project target frameworks are different than the lock file's target
frameworks. Lock file target frameworks: net8.0,net10.0. Project target frameworks net8.0.
```

That is the shape already recorded in `docs/agent/plans/2026-10-19-patch-packages.md`, and
the remedy there was the same: keep the version bump, regenerate the lock files with both
target frameworks present. `--force-evaluate` restores cleanly on every one of them, so the
bumps themselves resolve; only Dependabot's rewritten locks do not.

All four references live in one file, `src/OpenRebar.Infrastructure/OpenRebar.Infrastructure.csproj`,
so the four requests are one edit and `#249`/`#250` are the same bump from two directories.

HiGHS and xBIM were held back in October because a native solver or an IFC library can move
a golden figure and that step did not explain one. This step checks instead of assuming.

## Changes

- `Highs.Native` 1.14.0 to 1.15.1.
- `Xbim.Essentials` 6.0.587 to 6.1.605.
- `System.Text.Json` 10.0.13 to 10.0.14.
- Regenerate every `packages.lock.json` with both target frameworks still listed.

`Microsoft.Extensions.*` is not in this step. #262 raises it to 11.0.0 in Application only,
and against Infrastructure's 10.0.13 that resolves to a downgrade:

```
NU1605: Detected package downgrade: Microsoft.Extensions.Logging.Abstractions
from 11.0.0 to 10.0.13
```

A 10-to-11 move across the solution is a wider decision than a patch bump, and it needs a
person to take it.

## Acceptance

Measured on this branch, not argued:

| check | result |
|---|---|
| `dotnet restore --force-evaluate` | clean |
| `dotnet restore --locked-mode` | clean, NU1004 gone |
| `dotnet build` | 0 warnings, 0 errors |
| `dotnet format --verify-no-changes` | clean |
| the five test projects | 473 passed, 0 failed |
| `git status examples/` | no change |
| `check_dotnet_vulnerabilities.py --threshold high` | OK |

No golden figure moves, so there is nothing to explain under the rule in `AGENTS.md`. The
counted phrase stays 473.
