# Release notes

## v0.1.0-alpha.2

- Regenerate the Python and TypeScript SDKs from the hosted API contract. The
  REST identity response includes optional workspace context, and usage-plan limits
  include an optional monthly GPU scientific-job allowance. The SDK still covers
  the same 25 paths and 29 operations.
- The generated SDKs expect `credits` on Job and Run submission responses.
  Job responses also include queue status when provided by the platform.
- Explain how to reach the native CLI's Agent Studio grant form from a personal
  workspace and which accounts have access to the form.
- Use `get_account` and `list_projects` in the CLI quickstarts to check sign-in
  and project access.
- Expose the optional case-insensitive exact project-name filter in both SDKs.
- Enforce local Job wait limits during progress streams that contain only keepalive
  messages. Local timeouts still leave the durable Job available to resume.
- Keep client-generated Job polling delays within the configured limit after jitter.

## v0.1.0-alpha.1

Published on November 6, 2026 as a
[GitHub prerelease](https://github.com/unibio-intelligence/ubi-biologics-toolkit/releases/tag/v0.1.0-alpha.1).
The release includes the source archive, CLI and Python wheels and source
distributions, the TypeScript tarball, and `SHA256SUMS`.

- Standardize component directories and installation names as
  `ubi-biologics-cli`, `ubi-biologics-python` and `ubi-biologics-typescript`.
  The shell command is `ubi-biologics-cli`; Python import modules and the hosted
  native OAuth client identity are preserved.
- Use GitHub-only distribution, with npm and PyPI upload guards and documented
  local installation. Registry publisher setup is outside this release.
- Refresh provenance against committed platform/product main revisions and a
  newly fetched hosted OpenAPI document; the selected 25-path, 29-operation
  contract and client runtime sources are unchanged.
- Document the separate native OAuth login and project-scoped AI connection,
  same-account reconnect, one-hour read consent and zero-credit setup.
- Distinguish REST SDK credentials from MCP and Dashboard operator credentials,
  and retain the completed CLI/SDK qualification boundaries.
- Refresh the selected contract from the current hosted public API schema.
- Discover named MCP tools from the caller-authorized remote catalog and reject
  retired generic execution commands.
- Use FastMCP 4.1.2, bundle the native callback's Ubi branding, and sanitize
  dependency diagnostics without installing private platform modules.
- Rename the public client distribution to Ubi Biologics Toolkit.
- Use the canonical platform CLI tool contract, native OAuth client and secure
  resource-bound credential handling; remove the retired gateway aliases.
- Refresh the selected Python/TypeScript API contract and generated clients.
- Keep preview receipts, explicit price approval, stable submission retry keys,
  resumable Job waiting, cancellation and protected Artifact retrieval.
- Remove duplicate model bundles, solver packages, Julia runtimes and numerical
  fixtures. QSPQuest is the maintained standalone engine and model-library route.

Hosted access requires an account and follows platform permissions and charges.
