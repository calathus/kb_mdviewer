# S001 — Stage 1 implementation and verification

| Date | Agent | Scope | Baseline commit | Approval status |
|---|---|---|---|---|
| 2026-12-02 | Codex | S001 / Stage 1 | `70c2c09` | Accepted by the operator on 2026-12-02. |

## Initial workspace and plan

`pwd` and `git rev-parse --show-toplevel` both returned `/home/calathus/Projects/kb_mdviewer`. Initial `git --no-optional-locks status --short` was empty. The existing `.venv` had Python 3.12.3 and pip 24.0. The source package contained the starter placeholder, and the fixture tree contained three visible synthetic projects. The plan was to implement and smoke-test each page in order, exercise the acceptance matrix, then verify setup and document the result. [S001 task](../tasks/S001-basic-mdviewer.md) · [Specification](../specifications/MDViewer_Specification_v0.4.md)

## Implemented behavior and changed files

| Work package | Result |
|---|---|
| S1.1 | Flask factory, existing-venv setup, shared templates, stylesheet, and CLI. The home template and stylesheet passed a smoke check. |
| S1.2 | P1 discovers actual visible top-level directories, sorts them and includes empty projects. |
| S1.3 | P2 recursively lists eligible Markdown documents with physical URLs, display labels, and root-level documents. |
| S1.4 | P3 performs contained, bounded reads, renders escaped Markdown and uses local MathJax in the browser. Chromium rendered the nested zeta-function specimen. |
| S1.5 | Twelve HTTP/filesystem checks and eight browser checks passed, including exclusions, traversal, refresh, security, offline assets, and prefix navigation. |
| S1.6 | Verified fresh offline Python setup, inspected the built wheel, and supplied startup and test instructions, deployment example, notices and evidence. |

The implementation is in `src/kb_mdviewer/`, with acceptance tests in `tests/`. The only content change to the checked-in synthetic seed tree adds Markdown syntax examples to `Zeta Function.md`. Temporary copies carry all test mutations. The loopback proxy example is `deploy/nginx.example.conf`. [Setup and configuration](../../INSTALL.md) · [Decisions](../DECISIONS.md)

## Environment and dependency decisions

- Ubuntu 24.04.3 LTS, Linux `7.0.0-43-generic` (x86-64), unprivileged development account. Existing project `.venv` with Python 3.12.3 and pip 24.0. Pytest 9.2.0 and Playwright 1.65.3.
- Chromium headless shell 159.0.8154.6 (Playwright build 1255) and FFmpeg build 1013 installed under `.venv`. MathJax 3.2.2 with CommonHTML WOFF fonts bundled from the official npm release. See the notices for package versions and licenses. [Dependency pins](../../requirements-dev.txt) · [Third-party notices](../../THIRD_PARTY_NOTICES.md)
- Flask/Jinja and markdown-it-py's dollarmath plugin implement the specified stack. The browser converts only parser-produced math tokens. A fixed WSGI prefix lets the viewer build mounted URLs without forwarded-header trust. [Decisions](../DECISIONS.md)

## Verification

The acceptance command exited `0` with **20 passed in 5.91 seconds** and no skipped tests. `test_routes.py` covers HTTP and filesystem cases. `test_browser.py` runs real Chromium against synthetic temporary roots on ephemeral loopback ports. Test IDs in the command output correspond to the rows below.

```bash
MDVIEWER_TEST_SCREENSHOTS=docs/reports/assets/S001 .venv/bin/python -m pytest -ra -v
```

| Test ID | Command or evidence | Result | Details |
|---|---|---|---|
| S1-A01 | `test_s1_a01_projects` | PASS | Three visible projects in order, including the empty project. Root file and hidden project excluded. |
| S1-A02 | `test_s1_a02_recursive_project_tree` | PASS | Sorted hierarchy and nested lists scoped to the selected project. |
| S1-A03 | `test_s1_a03_opens_nested_document` | PASS | Chromium clicked through to Artin Reciprocity and checked physical URL, filename and breadcrumbs. |
| S1-A04 | `test_s1_a04_browser_navigation_and_direct_url` | PASS | Browser history, back-to-project and home links, direct URL and reload. |
| S1-A05 | `test_s1_a05_markdown_syntax` | PASS | Heading, emphasis, lists, table, quotation, inline code and fenced line breaks. |
| S1-A06 | `test_s1_a06_visible_inline_and_display_math` | PASS | MathJax inline layout and visible display math, including a fraction, aligned math and matrix. |
| S1-A07 | `test_s1_a07_math_edge_cases` | PASS | Literal code, prices and escaped currency, with readable prose around malformed math. |
| S1-A08 | `test_s1_a08_utf8_bom_and_unicode_names` | PASS | Japanese and accented names, spaces, escaped punctuation, and UTF-8 BOM. |
| S1-A09 | `test_s1_a09_refresh_reflects_changes` | PASS | Added, edited and removed project/file reflected on successive requests to the same app. |
| S1-A10 | `test_s1_a10_empty_and_missing` | PASS | Empty root and project messages, plus safe missing-route responses. |
| S1-A11 | `test_s1_a11_exclusions_and_symlinks` | PASS | Hidden content, other extensions, symlinks and FIFO excluded from both listings and direct access. |
| S1-A12 | `test_s1_a12_rejects_path_escape` | PASS | Raw, encoded, double-encoded, absolute, sibling and malformed paths rejected. Linux descriptor and fallback paths exercised. |
| S1-A13 | `test_s1_a13_hostile_markdown_and_filename` | PASS | Browser confirmed escaping, no active content or links, and restrictive response headers. |
| S1-A14 | `test_s1_a14_local_assets_with_wan_blocked` | PASS | Request interception denied external destinations. Browser saw local CSS, safe MathJax component and WOFF font loads, visible math, and zero external attempts. |
| S1-A15 | `test_s1_a15_bounded_and_safe_errors` | PASS | Exact-size and oversized reads, invalid UTF-8, file path depth, tree depth and entry budgets. |
| S1-A16 | `test_s1_a16_prefix_mount` | PASS | Chromium navigated under `/mdviewer/` and loaded the stylesheet, scripts and fonts within the prefix. |
| S1-A17 | `test_s1_a17_internal_links_and_unsupported_resources` | PASS | Same-project links from project root and nested folders worked. Unsupported targets did not fetch resources. |
| S1-A18 | `test_s1_a18_source_immutability` | PASS | Snapshot of paths, modification times and SHA-256 content before and after navigation matched. |
| S1-A19 | `test_s1_a19_numbered_folders_and_unprefixed_documents` | PASS | Simplified folder labels, numeric order, numbered links and direct project-root documents. |
| S1-A20 | `test_s1_a20_root_only_and_ordinary_folders` | PASS | Root-only project, ordinary nested folders and preserved Markdown filename. |

Browser screenshots from S1-A06 show the [project list](assets/S001/P1-projects.png), [recursive document tree](assets/S001/P2-document-tree.png), and [rendered mathematical document](assets/S001/P3-rendered-math.png).

Supplemental checks passed with exit `0`.

- `bash -n deploy/init-dev.sh` and `.venv/bin/python -m pip check`.
- `bash deploy/init-dev.sh --install --wheel-dir /tmp/kb-mdviewer-wheelhouse` in a fresh temporary source copy. Bootstrap reuse, `pip check`, and all 12 HTTP/filesystem tests also passed there.
- `python -m pip wheel --no-index --no-deps --no-build-isolation .` in the temporary copy. The wheel contained the viewer templates, 23 WOFF fonts, both bundled license texts, and third-party notices.
- The installed `.venv/bin/kb-mdviewer` started on an ephemeral loopback port with `/mdviewer/`, returned the fixture project list, and logged the HTTP status without the request path.

## Security, deviations and blockers

- Linux traversal uses no-follow directory descriptors and a regular-file check on the opened file. The fallback checks each component and requires a trusted filesystem without untrusted concurrent writers. All platforms assume the operator controls the configured root and its ancestors. File reads, directory entries, and recursion depth are bounded. The accepted depth configuration is 1–64, with a default of 32.
- The Markdown renderer escapes raw HTML, suppresses unsupported links and images, and turns valid same-project relative Markdown links into mounted URLs. The raw request check rejects invalid encoding where the server exposes the raw URI. Decoded filename components containing a `%HH` pattern are excluded to reject ambiguous double encoding.
- MathJax enables only base, AMS, and undefined-command display packages, applies the safe component, limits expansions and input size, and processes up to 256 formulas of at most 2,048 characters each per document. Inline styles in the content security policy support its layout. Scripts and fonts are restricted to the viewer origin.
- Screenshot review revealed that inline equations initially used MathJax's display layout. The viewer now passes the layout mode explicitly and S1-A06 checks the browser's computed inline layout.
- The sandbox blocked local socket creation. The Chromium and CLI checks ran with approved loopback access and synthetic input. Native Windows execution is `NOT RUN`. The PowerShell script was reviewed as source. The Nginx configuration is an example, and the prefix test exercised the actual WSGI mount. No acceptance checks were blocked.

## Final Git status and read-only evidence

The full-suite run checked SHA-256 of all 14 checked-in fixture files before and after execution, and every file matched. S1-A18 also checked temporary fixture paths, file and directory modification times, and document content across navigation. Automated verification used synthetic documents.

Final `git --no-optional-locks status --short` is recorded below. All changes are unstaged or untracked.

```text
 M CHANGELOG.md
 M INSTALL.md
 M README.md
 M SECURITY.md
 M TESTED.md
 M THIRD_PARTY_NOTICES.md
 M deploy/init-dev.ps1
 M deploy/init-dev.sh
 M docs/ARCHITECTURE.md
 M docs/DECISIONS.md
 M docs/DEVELOPMENT_PLAN.md
 M docs/PROGRESS.md
 M docs/reports/README.md
 M docs/tasks/S001-basic-mdviewer.md
 M pyproject.toml
 M tests/README.md
 M "tests/fixtures/documents/Riemann Hypothesis/001_Number Theory/001_Analytic Number Theory/Zeta Function.md"
?? deploy/nginx.example.conf
?? docs/reports/S001-stage1-implementation.md
?? docs/reports/assets/
?? requirements-dev.txt
?? src/kb_mdviewer/__init__.py
?? src/kb_mdviewer/__main__.py
?? src/kb_mdviewer/renderer.py
?? src/kb_mdviewer/repository.py
?? src/kb_mdviewer/routes.py
?? src/kb_mdviewer/static/
?? src/kb_mdviewer/templates/
?? tests/conftest.py
?? tests/test_browser.py
?? tests/test_routes.py
```

## Human acceptance

On 2026-12-02, the operator reported manually verifying the application using an external document repository containing scientific and technical Markdown documents and approved S001. The accepted behavior retains numerical prefixes in physical subfolder names and omits them from labels in the document tree and breadcrumbs.

All 20 mandatory automated checks passed on the documented Linux environment. Human approval closes S001 / Stage 1.
