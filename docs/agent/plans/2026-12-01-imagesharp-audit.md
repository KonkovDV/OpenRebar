# Plan: unblock the ImageSharp audit gate — 2026-12-01

## Context

A clean clone does not restore. `dotnet restore OpenRebar.sln --locked-mode` fails with NU1903 on
`Directory.Build.props`, because a sixth ImageSharp advisory landed after the suppression list was
written: GHSA-v76p-62qx-wwq2, CVE-2026-106118, high, published to the advisory database on
7 October 2026. The gate fires on Infrastructure, TestCorpus, RevitPlugin and Cli. CI runs the same
command, so the `473/473` line on the public pages cannot be reproduced from `main` as it stands.

The comment above the list says these advisories have no 3.1 patch. That is no longer the reason.
Every one of the six names 3.2.0 as patched. The reason to stay on 3.1.12 is that 3.2.0 asks for a
licence: a build against it stops with `Please obtain a license from https://sixlabors.com/pricing/`.
The paid line now starts inside 3.x, not at 4.0.

GHSA-v76p-62qx-wwq2 is a heap out-of-bounds write in the fax decompressor for a tiled TIFF. It is
reachable from this program. `PngIsolineParser` calls `Image.IdentifyAsync` and
`Image.LoadAsync<Rgba32>` on the default configuration, which picks the decoder by sniffing the
bytes, and `SupportedExtensions` offers `.tiff` outright. `MaxFrames` does not narrow the format.
Three of the five already suppressed are also reachable that way: GHSA-wmxv-xphr-5c9g through the
BigTIFF entry count, GHSA-j3p4-wp97-rph4 through a float TIFF, GHSA-gwg2-r3hj-4w44 through an ICC
profile. The two CCITT encoder rows are not: this program writes PNG.

## Changes

- Add GHSA-v76p-62qx-wwq2 to `NuGetAuditSuppress`.
- Rewrite the comment to say why the line is pinned: the 3.x patch is behind a licence.
- Record the reachable rows in the comment, so the next reader sees the exposure and not just a list.

Nothing else moves. The package stays at 3.1.12 and no golden figure changes.

## Not in this step

Closing the exposure is a separate decision, and it costs either money or a contract bump:

- buy a SixLabors licence and take 3.2.0, which clears all six rows; or
- drop `.tiff` from `SupportedExtensions` and pin a `Configuration` holding only the modules this
  program reads, which puts the TIFF and BigTIFF decoders out of reach for nothing. The
  `sourceFormat` enum in `contracts/aerobim-reinforcement-report.schema.json` lists `tiff`, so that
  path needs a schema bump.

## Acceptance

`dotnet restore OpenRebar.sln --locked-mode -p:EnableWindowsTargeting=true -p:Platform=x64`
succeeds. The solution builds with no warnings. The five test projects pass. No golden figure
changes.
