# Verification record

## Starter scaffold

The archive is a development starter, not an application release. Observed during archive preparation (Linux, Python 3.13.5, temporary checkout as an unprivileged user): Bash syntax and help PASS; fresh `.venv` bootstrap PASS; repeated bootstrap PASS; rejection of installation and testing before a dependency manifest exists PASS. TOML parsing, README local link existence and preservation of all 20 acceptance-test rows from v0.3 PASS. No dependency install or network download was exercised. No Stage 1 application or browser acceptance tests have been run. Native Windows execution is NOT RUN.

## Stage 1

On 2026-12-02, S1-A01–S1-A20 all passed on Ubuntu 24.04.3 with Python 3.12.3 and Playwright Chromium 159.0.8154.6. The installed loopback CLI and a fresh offline Linux Python setup were also verified. Native Windows execution is `NOT RUN`. [Environment, commands, and evidence](docs/reports/S001-stage1-implementation.md)

The operator reported manually verifying the viewer with an external repository of scientific and technical Markdown documents and approved Stage 1 on 2026-12-02. The accepted behavior retains numerical prefixes in physical subfolder names and omits them from the document tree and breadcrumb labels.
