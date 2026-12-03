# Progress

## 2026-12-02 — S001 implementation and acceptance

S001 was explicitly authorized and implemented. The loopback viewer provides P1 project discovery, P2 recursive Markdown navigation and P3 rendered documents with local browser math. The 20 acceptance checks passed on Ubuntu with Python 3.12 and Playwright Chromium, including browser navigation with WAN requests blocked. Temporary fixture snapshots and checkout fixture hashes verified read-only navigation. The pinned package setup and wheel contents were verified in a fresh Linux venv using local wheels.

Native Windows execution is `NOT RUN`. The optional `/mdviewer/` mount passed through the local WSGI server. The Nginx file is an example and was reviewed as configuration text. [S001 report and evidence](reports/S001-stage1-implementation.md)

The operator manually verified the viewer with an external repository of scientific and technical Markdown documents and approved S001. Stage 1 is complete. Physical subfolder names retain their numerical prefixes. The document tree and breadcrumbs omit those prefixes in display labels. [Task and authorization](tasks/S001-basic-mdviewer.md) · [Agent instructions](../AGENTS.md)

## 2026-12-02 — S000 starter

The starter included v0.4, initialization scripts, and synthetic fixtures. Linux bootstrap create/reuse was verified in a temporary checkout. Application acceptance and native Windows execution were `NOT RUN` at that point. [Historical verification](../TESTED.md#starter-scaffold)
