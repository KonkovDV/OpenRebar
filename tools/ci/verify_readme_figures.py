#!/usr/bin/env python3
"""Verify the figures on the public pages against the artifacts they come from.

`verify_readme_regression_claim.py` holds the test count to the TRX totals. Every
other number on `README.md` and `README.ru.md` was prose until this script: the
house-slab geometry, the three area figures, the report contract, the normative
profile, the pixel ceiling. Each is checked here against the file that produced
it, so a figure cannot drift from the run it describes without failing CI.

Sources:

* `examples/dxf/simple-slab/expected/input.result.json` — the golden report of
  the run both pages describe. Regenerate it with
  `tools/examples/generate_expected_outputs.sh`.
* `src/OpenRebar.Infrastructure/ImageProcessing/PngIsolineParser.cs` — the pixel
  ceiling, read from the constant rather than from a comment about it.

Each claim names the page text that anchors it, so rewording a sentence does not
break the check but changing a number does. `CLAIMS_REGISTRY.md` lists every
claim with the command that reproduces it.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "examples" / "dxf" / "simple-slab" / "expected" / "input.result.json"
PARSER = (
    ROOT
    / "src"
    / "OpenRebar.Infrastructure"
    / "ImageProcessing"
    / "PngIsolineParser.cs"
)
PAGES = {"en": ROOT / "README.md", "ru": ROOT / "README.ru.md"}

#: How close the value has to sit to its anchor, in characters.
WINDOW = 48


@dataclass(frozen=True)
class Claim:
    """One figure on the public pages and where it is checked against."""

    key: str
    value: str
    anchor_en: str
    anchor_ru: str
    #: Rendered form on the Russian page, when it differs (decimal comma).
    value_ru: str | None = None

    def rendered(self, lang: str) -> str:
        if lang == "ru" and self.value_ru is not None:
            return self.value_ru
        return self.value

    def anchor(self, lang: str) -> str:
        return self.anchor_ru if lang == "ru" else self.anchor_en


def _dig(payload: Any, path: str) -> Any:
    node = payload
    for part in path.split("."):
        if part.endswith("]"):
            name, index = part[:-1].split("[")
            node = node[name][int(index)]
        else:
            node = node[part]
    return node


def _trim(value: float) -> str:
    """Two decimal places, trailing zeros removed — the page's own convention."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text or "0"


def _comma(text: str) -> str:
    return text.replace(".", ",")


def build_claims(report: dict[str, Any], max_pixels: int) -> list[Claim]:
    zone = _dig(report, "zones[0]")
    slab = report["slab"]
    check = report["verification"]
    profile = report["normativeProfile"]

    edge = _trim(check["edgeDevelopmentAreaM2"])
    deficit = _trim(check["realDeficitAreaM2"])
    under = _trim(check["underReinforcedAreaM2"])

    millions = max_pixels // 1_000_000

    return [
        Claim("slab.diameterMm", f"Ø{zone['diameterMm']}", "Ø", "Ø"),
        Claim("slab.spacingMm", f"{zone['spacingMm']} mm", "at", "шагом",
              value_ru=f"{zone['spacingMm']} мм"),
        Claim("slab.thicknessMm", f"{slab['thicknessMm']} mm thick", "slab",
              "толщиной", value_ru=f"толщиной {slab['thicknessMm']} мм"),
        Claim("slab.coverMm", f"cover {slab['coverMm']} mm", "cover",
              "защитный слой", value_ru=f"защитный слой {slab['coverMm']} мм"),
        Claim("slab.effectiveDepthMm", f"{slab['effectiveDepthMm']} mm",
              "effective depth", "Рабочая высота",
              value_ru=f"{slab['effectiveDepthMm']} мм"),
        Claim("slab.spanMm", f"{slab['boundingBox']['width']} mm span", "bars run",
              "идут через", value_ru=f"пролёт {slab['boundingBox']['width']} мм"),
        Claim("zone.rebarCount", f"{zone['rebarCount']} bars", "bars",
              "стержней", value_ru=f"{zone['rebarCount']} стержней"),
        Claim("verification.edgeDevelopmentAreaM2", edge,
              "edgeDevelopmentAreaM2", "edgeDevelopmentAreaM2",
              value_ru=_comma(edge)),
        Claim("verification.realDeficitAreaM2", deficit,
              "realDeficitAreaM2", "realDeficitAreaM2", value_ru=_comma(deficit)),
        Claim("verification.underReinforcedAreaM2", under,
              "underReinforcedAreaM2", "underReinforcedAreaM2",
              value_ru=_comma(under)),
        Claim("schemaVersion", report["schemaVersion"],
              "schemaVersion", "schemaVersion"),
        Claim("contractId", report["contractId"], "contract", "контракт"),
        # The Russian page spells the code in Cyrillic; the report holds Latin.
        Claim("normativeProfile.designCode", profile["designCode"],
              "Norms", "Нормы",
              value_ru=profile["designCode"].replace("SP ", "СП ")),
        Claim("normativeProfile.tablesVersion", profile["tablesVersion"],
              "tables", "таблицы"),
        Claim("png.maxImagePixels", f"{millions} million pixels", "frame",
              "Кадр", value_ru=f"{millions} миллионов пикселей"),
    ]


def read_max_pixels(text: str) -> int:
    match = re.search(r"MaxImagePixels\s*=\s*([0-9_]+)", text)
    if match is None:
        raise SystemExit("MaxImagePixels not found in PngIsolineParser.cs")
    return int(match.group(1).replace("_", ""))


def check(claims: list[Claim]) -> list[str]:
    failures: list[str] = []
    for lang, path in PAGES.items():
        if not path.exists():
            failures.append(f"{path.name}: missing")
            continue
        text = path.read_text(encoding="utf-8")
        for claim in claims:
            value = claim.rendered(lang)
            anchor = claim.anchor(lang)
            # A value that already contains its anchor carries its own context.
            if anchor in value:
                if value in text:
                    continue
                failures.append(f"{path.name}: {claim.key} expects {value!r}, absent")
                continue
            near = re.compile(
                re.escape(anchor) + r".{0,%d}?" % WINDOW + re.escape(value),
                re.DOTALL,
            )
            if near.search(text):
                continue
            if value in text:
                failures.append(
                    f"{path.name}: {claim.key} shows {value!r} but not within "
                    f"{WINDOW} characters of {anchor!r}"
                )
            else:
                failures.append(f"{path.name}: {claim.key} expects {value!r}, absent")
    return failures


def main() -> int:
    if not REPORT.exists():
        print(f"BLOCKED: {REPORT.relative_to(ROOT)} is missing")
        return 1
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    claims = build_claims(report, read_max_pixels(PARSER.read_text(encoding="utf-8")))

    failures = check(claims)
    if failures:
        print(f"BLOCKED: {len(failures)} figure(s) on the public pages do not match")
        for line in failures:
            print(f"- {line}")
        print(
            "\nThe artifact is the source. Either the page is stale, or the run "
            "changed and the change belongs in the pull request."
        )
        return 1

    print(f"OK: {len(claims)} figures on both pages match their artifacts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
