# Release preparation

The first public release is
[v0.1.0-alpha.1](https://github.com/unibio-intelligence/ubi-biologics-toolkit/releases/tag/v0.1.0-alpha.1).
The owner's authorization covered that exact candidate. Obtain explicit owner
authorization for each future publication. CI verifies the toolkit without
publishing artifacts.

Develop fixes in the authoritative private source and prepare a focused export
against the current public default branch. QSPQuest owns the maintained standalone
models.

Before selecting a release:

1. Refresh reviewed client inputs with the private preparation helper, regenerate
   from the bundled API schema and confirm generation produces no differences.
2. Run Python and TypeScript suites, including actual MCP transport, native OAuth
   lifecycle and safe error handling. Run authenticated preproduction qualification
   against the exact intended hosted endpoints. Record what is and is not exercised;
   deterministic fixtures do not establish a live login or production workflow.
   Verify that /.well-known/ubi-cli-client.json is served with the reviewed native
   identity and exact loopback callback, or configure an explicitly approved static
   client. Do not publish a default-login quickstart against a missing document.
   Compare the deployed `tools/list` with the named-tool contract used by the
   candidate. A successful login against an older generic gateway does not
   qualify named scientific reads or executions. Complete the separate
   [project-scoped AI connection](connect-cli.md), verify identity and Project
   reads, and retain the resolved client/resource/permission/expiry/budget bounds.
   Resolve deployment mismatches before publication.
3. Build both Python wheels/source distributions and the local TypeScript tarball.
   Install outside the source checkout; verify imports, CLI help and workflow exports.
4. Create the deterministic source archive with scripts/package-release.py, verify
   its hashes and build Dockerfile.verify from the clean extracted archive.
5. Review exact package/source contents, licenses, dependency inventory, final
   repository/issue links and GitHub repository permissions.
6. Submit the final unchanged candidate to the required Fable review and retain
   its outcome privately. Substantive changes require re-review before publication.

```bash
uv build --package ubi-biologics-cli
uv build --package ubi-biologics-python
(cd packages/ubi-biologics-typescript && npm pack --pack-destination ../../dist)
uv run python scripts/package-release.py --output dist/ubi-biologics-toolkit-source.tar.gz
docker build -f Dockerfile.verify -t ubi-biologics-toolkit:verify .
```

After authorization, open a public pull request for the reviewed export and
merge it once the required review and checks pass. Attach the reviewed artifacts
and their checksums to the versioned GitHub release.

Do not publish to npm or PyPI. Registry sign-in, package-name reservation,
publisher verification and registry tokens are outside the current release.
The TypeScript package has `private: true`; both Python distributions carry
`Private :: Do Not Upload`. These guards preserve local packing and installation.
Removing them requires a new owner decision and review.
