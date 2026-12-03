# kb_mdviewer — KnowledgeBarn MDViewer

A lightweight web-based Markdown viewer with hierarchical project navigation, mathematical expression rendering and dynamic HTML generation for scientific and technical knowledge management.

**Status: S000 starter scaffold; S001 / Stage 1 implementation not started.** This repository is not yet a runnable viewer. Target application version: 0.1.0.

## Initial scope

Browse real project directories, select a Markdown file from a nested tree, and read the rendered document with mathematics. The viewer is read-only and independent of the converter, authentication, repository writer and browser extension. The document repository is separate from the source checkout. Conversation titles without a folder prefix are stored directly under their project directory. See the full [Stage 1 specification](docs/specifications/MDViewer_Specification_v0.4.md).

## Development setup

Prerequisites: Git and Python 3.10+ (with venv/pip). Linux/WSL and native Windows use matching setup scripts; detailed instructions and troubleshooting are in [INSTALL.md](INSTALL.md).

Linux / WSL, from the repository root:

```bash
bash deploy/init-dev.sh
source .venv/bin/activate
```

Windows PowerShell, from the repository root:

```powershell
.\deploy\init-dev.ps1
.\.venv\Scripts\Activate.ps1
```

The starter scripts create/reuse `.venv`. Dependency installation and application tests are not yet available: S001 must supply pinned `requirements-dev.txt`, source and tests. See INSTALL.md for the explicit `--install` / `-Install` options and network approval rules. No Pandoc, XeLaTeX or `.env` is required for Stage 1. Do not mistake a successful venv bootstrap for a verified viewer.

## Agent workflow

Open the repository root in VS Code (`code .`). Start a new Codex conversation and ask it to summarize the current project instructions without modifying files. After reviewing its response, authorize S001 using the task in `docs/tasks/`. The agent must follow the specification and report results, then stop for review. Humans approve changes, commits, tags and releases.

## Documentation guide

| File or directory | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | Agent authority, active scope and restrictions |
| [INSTALL.md](INSTALL.md) | Platform setup, dependency and test instructions |
| [SECURITY.md](SECURITY.md) | Trust boundary and vulnerability handling |
| [CHANGELOG.md](CHANGELOG.md) | Actual changes and release history |
| [TESTED.md](TESTED.md) | Observed verification; no implied application readiness |
| [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md) | Requirements index and scope |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Component boundaries and data flow |
| [docs/DEVELOPMENT_PLAN.md](docs/DEVELOPMENT_PLAN.md) | Stages and approval gates |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Decisions and open questions |
| [docs/PROGRESS.md](docs/PROGRESS.md) | Current status and active task |
| [docs/VERIFICATION.md](docs/VERIFICATION.md) | Application verification procedure |
| [docs/AGENT_VERIFICATION.md](docs/AGENT_VERIFICATION.md) | Agent instruction and scope tests |
| [docs/RELEASE_PROCEDURE.md](docs/RELEASE_PROCEDURE.md) | Review, tagging and GitHub publication |
| [docs/specifications/](docs/specifications/) | Versioned implementation specifications and template |
| [docs/tasks/](docs/tasks/) | Explicitly authorized work assignments |
| [docs/reports/](docs/reports/) | Implementation reports and template |
| [docs/releases/](docs/releases/) | Release notes prepared before tagging |
| [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) | Dependency attribution inventory to complete |
| `deploy/` | Local initialization scripts; future example proxy configuration |
| `src/kb_mdviewer/` | Reserved source package; implementation pending |
| `tests/fixtures/documents/` | Synthetic sample document root, not real user data |

## Security and license

Stage 1 is local development only. Do not expose private documents remotely before the authentication and deployment gate. See SECURITY.md. Proposed MIT license is supplied in LICENSE; confirm the ownership notice before publishing.
