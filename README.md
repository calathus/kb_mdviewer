# kb_mdviewer — KnowledgeBarn MDViewer

A lightweight web-based Markdown viewer with hierarchical project navigation, mathematical expression rendering and dynamic HTML generation for scientific and technical knowledge management.

**Stage 1 is implemented and awaiting human review.** The local development viewer is version 0.1.0. See the [implementation and verification report](docs/reports/S001-stage1-implementation.md).

## Initial scope

Browse real project directories, select a Markdown file from a nested tree, and read the rendered document with mathematics. The viewer is read-only and independent of the converter, authentication, repository writer and browser extension. The document repository is separate from the source checkout. Conversation titles without a folder prefix are stored directly under their project directory. See the full [Stage 1 specification](docs/specifications/MDViewer_Specification_v0.4.md).

## Development setup

Use Git and Python 3.10+ with venv and pip. The following commands provision the pinned Python packages and the browser test runner from their official distributions. See [INSTALL.md](INSTALL.md) for offline setup and configuration.

### Linux or WSL

```bash
bash deploy/init-dev.sh --install --install-browser --allow-downloads --test
MDVIEWER_DOCUMENT_ROOT="$PWD/tests/fixtures/documents" .venv/bin/kb-mdviewer
```

### Windows PowerShell

```powershell
.\deploy\init-dev.ps1 -Install -InstallBrowser -AllowDownloads -Test
$env:MDVIEWER_DOCUMENT_ROOT = (Resolve-Path 'tests/fixtures/documents').Path
.\.venv\Scripts\kb-mdviewer.exe
```

Open [the local viewer](http://127.0.0.1:8081/) and select a project, then a Markdown document. Reload to see changes made by the document owner. Use the synthetic fixtures for development and tests.

## Agent workflow

Open Codex at the repository root. Review the Stage 1 report and working tree before authorizing any commit, tag, release, or subsequent stage. [Agent instructions](AGENTS.md)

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
| [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) | Dependency attribution and bundled asset licenses |
| `deploy/` | Local initialization scripts and loopback proxy example |
| `src/kb_mdviewer/` | Application source, templates and locally served assets |
| `tests/fixtures/documents/` | Synthetic sample document root, not real user data |

## Security and license

Stage 1 runs on loopback for local development. Keep private documents local until the authentication and deployment gate. Confirm the MIT ownership notice before publication. [Security policy](SECURITY.md) · [License](LICENSE)
