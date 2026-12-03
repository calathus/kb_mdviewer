# Changelog

## v0.1.0 — Stage 1 release draft

- Established the `kb_mdviewer` repository naming and agent-scoped workflow.
- Included v0.4 implementation specification, initialization scripts, documentation and synthetic seed fixtures.
- Added a read-only loopback project browser, recursive Markdown tree, and document view with local MathJax. Numerical prefixes remain in physical subfolder names and are hidden in the tree and breadcrumb labels.
- Added pinned dependencies, browser provisioning, setup instructions, and a loopback Nginx example.
- Passed all 20 acceptance tests (S1-A01–S1-A20) on Ubuntu, including real browser navigation and math rendering with external requests blocked. The operator manually verified the viewer with an external repository of scientific and technical Markdown documents and approved S001.
- Native Windows execution and live Nginx deployment are unverified. [v0.1.0 release notes](docs/releases/v0.1.0.md)
