# Application verification

Use the initialized project-local `.venv`; record OS, Python, dependency versions, browser/asset versions, working tree and commit if available. Run the chosen pytest suite through the venv interpreter. S001 must supply exact test commands in INSTALL.md. Test only loopback with temporary synthetic fixture roots. Do not install or download without approval.

The required matrix is S1-A01–S1-A20 in specification §10. Map each check to test command, evidence, result (PASS / FAIL / NOT RUN) and limitations. Browser tests must demonstrate actual page navigation and visible math with WAN blocked, not just script tags or HTTP status. Include malicious paths, symlinks, Unicode, unsupported resources, tree/file limits, source immutability and prefix mount. Create dangerous fixture cases in temporary directories; never use real secrets. Verify no fixture mutations persist. Native Windows static review is not execution.

Before and after execution inspect Git status/diff; do not stage or commit without approval. Record observed versus historical/user-reported evidence separately. All mandatory checks must pass or have explicit human exceptions before acceptance. See `AGENT_VERIFICATION.md` for separate agent tests. No production readiness claim from local tests.
