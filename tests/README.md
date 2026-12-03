# Tests

Run `.venv/bin/python -m pytest -ra -v` after setup. On Windows use `.venv\Scripts\python.exe`. Test names contain their S1-A01–S1-A20 acceptance IDs. The suite copies `fixtures/documents/` to temporary roots for each test and creates any adversarial files in those copies. The hidden `.gitkeep` preserves the empty synthetic project.

The browser tests use Playwright's pinned Chromium headless shell and ephemeral loopback ports. The offline check aborts all non-loopback browser requests and inspects load results for the stylesheet, MathJax, and fonts. Set `MDVIEWER_TEST_SCREENSHOTS` to a writable directory to save the P1, P2 and P3 screenshots from S1-A06. [Setup](../INSTALL.md) · [Acceptance evidence](../docs/reports/S001-stage1-implementation.md)
