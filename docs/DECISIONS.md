# Decisions

| ID | Status | Decision / rationale |
|---|---|---|
| D01 | User established | Repository `kb_mdviewer`, KnowledgeBarn prefix `kb_`. Keep existing math-md2pdf name. |
| D02 | User established | P1 → P2 → P3 with dynamic templates and mathematical rendering. |
| D03 | User established | `*001_Name`, `*001_002_Name` define folders; numeric routing prefix on ordinary conversations; unprefixed conversations map directly to project root. |
| D04 | User established | Future extension hides title convention; Stage 1 assumes existing directory tree. |
| D05 | Proposed default | Python 3.10+, Flask/Jinja, math-aware Markdown and locally bundled MathJax. |
| D06 | Proposed default | src package layout, in-memory HTML, loopback 8081, limits and security rules in v0.4. |
| D07 | Proposed default | MIT license, Python initialization scripts; pinned dependencies selected in S001. |
| D08 | Deferred | Writer conflict/rename policy, folder definition README, adapter feasibility, actual deployment root and identity service. |

Log new decisions with date, rationale, alternatives, impact and approval status. Do not treat a proposed choice as an established production setting.
