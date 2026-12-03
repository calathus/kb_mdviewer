# S001 — Basic MDViewer

Implemented and verified on Linux after explicit authorization. Human review is pending. Root `AGENTS.md` governs scope. See [specification v0.4](../specifications/MDViewer_Specification_v0.4.md) and the [S001 implementation report](../reports/S001-stage1-implementation.md).

Goal: working P1 project list → P2 recursive document tree → P3 rendered Markdown with browser math, using actual configured repository and dynamic templates.

Perform S1.1–S1.6 in order. Inspect checkout and seed fixtures, plan, choose and pin dependencies (request approval for downloads), complete package/install setup, implement safe routes and renderer, create remaining fixtures and test cases, bundle math assets and licenses, verify all S1-A01–S1-A20. Document loopback startup and example proxy only. Do not implement later stages or touch actual document data. Do not commit/push/deploy.

Deliver source/tests/fixtures, dependency pins, setup/start instructions, third-party notices, example Nginx configuration, `docs/reports/S001-stage1-implementation.md` and updated progress. Include initial/final Git status, test matrix and evidence, environment, design decisions, failures and unresolved items. Stop for human review. Completion requires all mandatory passes or explicit accepted exceptions.
