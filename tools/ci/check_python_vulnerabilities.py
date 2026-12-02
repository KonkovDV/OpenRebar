#!/usr/bin/env python3
"""Fail CI when osv-scanner reports vulnerabilities at the configured severity.

The sibling of `check_dotnet_vulnerabilities.py`, deliberately in the same shape:
the same severity vocabulary, the same `--threshold`, the same BLOCKED and OK
lines. One lane should not be read differently from the other.

It exists because osv-scanner has no severity threshold of its own — it exits 1
on any finding — and a gate that cannot be told what matters is a gate that gets
switched off. The ML lane is a developer and CI concern, not part of the
published archive, so a moderate advisory there should be visible without
stopping a release.

There is no accepted-advisory set here on purpose. `ml/osv-scanner.toml` once
held 164 blanket rows under one copy-pasted justification, all expiring on one
day, read by nothing; they were removed in #268 after the pins that closed them
landed. If a row ever has to be accepted, it belongs here as a named row with
its own reason, reviewed like any other change.

Input is the JSON osv-scanner writes:

  osv-scanner scan source --lockfile ml/requirements.locked.txt --format json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

SEVERITY = {"low": 1, "moderate": 2, "high": 3, "critical": 4}


def _severity(vulnerability: dict[str, Any], group_max: dict[str, str]) -> str:
    """The advisory's severity word, falling back to its CVSS score."""
    database = vulnerability.get("database_specific") or {}
    word = str(database.get("severity", "")).lower()
    if word in SEVERITY:
        return word

    # No word on the row: read the group's CVSS base score instead. The bands are
    # CVSS v3.1's own, so a row without a word is not quietly treated as low.
    raw = group_max.get(str(vulnerability.get("id", "")))
    try:
        score = float(raw)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return "unknown"
    if score >= 9.0:
        return "critical"
    if score >= 7.0:
        return "high"
    if score >= 4.0:
        return "moderate"
    return "low"


def findings(payload: dict[str, Any], threshold: str) -> list[tuple[str, str, str, str, str]]:
    minimum = SEVERITY[threshold]
    result: list[tuple[str, str, str, str, str]] = []
    for source_result in payload.get("results", []):
        source = str((source_result.get("source") or {}).get("path", "unknown-source"))
        for package in source_result.get("packages", []):
            identity = package.get("package") or {}
            name = str(identity.get("name", "unknown-package"))
            version = str(identity.get("version", "unknown-version"))

            group_max: dict[str, str] = {}
            for group in package.get("groups") or []:
                for identifier in group.get("ids") or []:
                    group_max[str(identifier)] = str(group.get("max_severity", ""))

            for vulnerability in package.get("vulnerabilities") or []:
                severity = _severity(vulnerability, group_max)
                if SEVERITY.get(severity, 0) < minimum:
                    continue
                advisory = str(vulnerability.get("id", "unknown-advisory"))
                result.append((severity, name, version, advisory, source))
    return sorted(result, key=lambda item: (-SEVERITY.get(item[0], 0), item[1], item[2], item[3]))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--threshold", choices=sorted(SEVERITY, key=SEVERITY.get), default="high")
    args = parser.parse_args()

    if not args.report.exists():
        print(f"BLOCKED: {args.report} is missing")
        return 1

    text = args.report.read_text(encoding="utf-8").strip()
    if not text:
        print(f"BLOCKED: {args.report} is empty, so the scan did not run")
        return 1
    payload = json.loads(text)

    blocked = findings(payload, args.threshold)
    if not blocked:
        print(f"OK: no Python vulnerabilities at {args.threshold} severity or higher")
        below = sum(
            len(package.get("vulnerabilities") or [])
            for source_result in payload.get("results", [])
            for package in source_result.get("packages", [])
        )
        if below:
            print(f"   {below} finding(s) below {args.threshold}, listed in the scan artifact")
        return 0

    print(f"BLOCKED: {len(blocked)} Python vulnerabilities at {args.threshold} severity or higher")
    for severity, package, version, advisory, source in blocked:
        print(f"- {severity.upper()}: {package}@{version} {advisory} [{source}]")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
