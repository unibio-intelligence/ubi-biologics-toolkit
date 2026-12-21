# Client qualification

This page records the evidence for the
[v0.1.0-alpha.1 prerelease](https://github.com/unibio-intelligence/ubi-biologics-toolkit/releases/tag/v0.1.0-alpha.1).
The live results below were recorded before the components were renamed to
`ubi-biologics-*`. Local checks covered the renamed packages. The November 6,
2026 live onboarding check covered read-only Project access for all three
installed clients. See the [getting-started guide](../README.md#getting-started).

## Verified live behavior

- Installed native CLI: all eight read checks passed, covering connection/tool
  discovery, capabilities, identity, Project listing, resources, prompts and quota.
- Resolved CLI grant: exact native client and main MCP resource, read permission,
  only identity and Project listing, one Project, zero credits and a one-hour
  lifetime. Project listing returned only the approved Project.
- Installed Python and TypeScript SDKs: one approved scientific workflow each
  reached success, with Job events, protected Artifact downloads, matching
  checksums and original-key replay returning the same Job.

These results apply to the recorded runs and accounts. Set up your own access
using the [connection guide](connect-cli.md).

## Source inputs for v0.1.0-alpha.1

| Input | Revision or SHA-256 |
| --- | --- |
| Platform main | `66a4c0e227eb7650f5ee612c4b3140cd48270a5c` |
| Product main | `809c550a7bb597a704d0457573a7d78e2d95bbfd` |
| Hosted public OpenAPI | `330a625aa3e3456b9540744ba224ead6d75c85f9b2673156a3b6d1d5dcc5862a` |

The tagged `SOURCE_MANIFEST.json` records the prerelease input hashes. The SDK
selection covers 25 paths and 29 operations with their referenced schemas. The
source manifest in the current checkout tracks its own SDK inputs.

## Publication status

GitHub hosts the prerelease and its checksums. Each future release requires its
own exact-candidate review, GitHub permission verification and explicit publication
authorization. See the [release preparation guide](releasing.md).
