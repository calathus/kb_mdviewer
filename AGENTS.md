# AGENTS.md — KnowledgeBarn MDViewer

## Repository and authority

These instructions apply to the whole `kb_mdviewer` repository. Work only in the intended workspace. Before changes, inspect `pwd` (or PowerShell equivalent), `git rev-parse --show-toplevel` if initialized, `git status --short`, and applicable instruction files. Preserve existing user work. The source checkout is NOT the runtime document repository. Report a wrong workspace, missing specification or conflicting instructions before making changes.

**Only S001 / Stage 1 is authorized, and only when the user requests execution.** Summarization and inspection prompts do not authorize implementation. Completion does not authorize a later stage. Read `docs/tasks/S001-basic-mdviewer.md`, `docs/specifications/MDViewer_Specification_v0.4.md` in full, `docs/PROGRESS.md`, `docs/VERIFICATION.md`, `SECURITY.md`, and `INSTALL.md`. The specification is the detailed functional authority; this file governs scope. Record contradictions instead of silently rewriting requirements.

## Current objective

Deliver P1 project list → P2 recursive Markdown tree → P3 rendered document with browser-typeset mathematics. Use the configured `MDVIEWER_DOCUMENT_ROOT`, actual files and reusable templates; generate HTML in memory on every request. The existing hierarchy is assumed to have been generated upstream: `*001_Number Theory` defines a folder, `*001_002_Algebraic Number Theory` defines its child; `001_002_Class Field Theory` routes a document there. Unprefixed conversations become documents directly under the project root. Hide numeric prefixes in subfolder display names, not actual paths. Do not implement the title parser or repository writer.

## Boundaries

- Stage 1 only: no authentication implementation, browser extension, repository generation/writes, AI, PDF/TeX conversion, editor/uploads, advanced reader features, or public/production deployment.
- Use Python/Flask/Jinja, a math-aware Markdown parser and locally bundled MathJax as the proposed stack; justify alternatives against the specification. Use `src/kb_mdviewer/` package layout. Pin runtime, build and test dependencies; retain third-party license notices. Complete `requirements-dev.txt` before claiming reproducible setup. No remote CDN at runtime.
- Use the supplied initialization scripts; check the actual `.venv` interpreter and dependencies. Do not install system packages, use administrator privileges, download packages/assets, contact external services, or change network configuration without explicit approval. Request approval for specific missing dependencies; do not claim verification when blocked. Tests use loopback and temporary synthetic fixtures, not private research data.
- Follow specification Section 8: secure containment, no symlinks/hidden items, bounded reads/scans, safe Markdown and math, escape templates, no external automatic resources. Do not weaken checks or tests to make them pass. No write access to runtime documents. Bind to loopback. No live Nginx, Cloudflare, authentication or math-md2pdf changes.
- No destructive Git operations, fetch/pull during inspection without permission, commits, pushes, tags, publishing or service restarts unless explicitly authorized. Prefer `git ls-remote` when remote verification alone is requested. Never read credentials unnecessarily or include them in reports.

## Execution and deliverables

1. Inspect workspace and give a short plan. Execute S1.1–S1.6 within the authorized task; do not stop at planning unless blocked.
2. Implement source, templates, CSS, local math assets and package/dependency configuration. Extend seed fixtures and add tests, including actual browser navigation and visible math. Add only an example proxy configuration, not a live deployment.
3. Run all S1-A01–S1-A20 tests; record commands, environment, evidence and PASS/FAIL/NOT RUN. Never count skipped/unexecuted tests as passes. Do not claim native Windows testing from static review. Verify source documents unchanged.
4. Finish README/INSTALL startup and test commands, third-party notices, `docs/reports/S001-stage1-implementation.md`, and `docs/PROGRESS.md`. Use the report template. Record decisions in DECISIONS.md without silently changing scope. Report all deviations/blockers and initial/final Git status.
5. Stop at the human approval gate. Stage 1 is complete only when all required tests pass or the user explicitly accepts an exception. No subsequent stage, publication or deployment without authorization.
