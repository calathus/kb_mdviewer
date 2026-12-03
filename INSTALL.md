# Development installation

## 1. Prerequisites

Use Python 3.10+ with venv and pip, and Git. The browser tests require Playwright's Chromium headless shell and its platform libraries. The development scripts install only into `.venv`. On Windows, the symlink acceptance check needs permission to create symlinks as a normal user.

Ubuntu/Debian/Kubuntu/WSL, if prerequisites are missing (human operator only):

```bash
sudo apt update
sudo apt install git python3 python3-venv python3-pip
```

Native Windows: install Git and Python 3.10+ from trusted sources; ensure `py -3` or `python` works. Use PowerShell. If local script execution is blocked, inspect the scripts and local policy first; do not globally lower execution policy. WSL uses the Linux script.

## 2. Get the source

After the GitHub repository exists, clone it (or use the already extracted starter checkout):

```bash
git clone https://github.com/calathus/kb_mdviewer.git
cd kb_mdviewer
```

Do not clone over an existing checkout. Run all commands from the project root unless noted.

## 3. Bootstrap the environment

Linux/WSL:

```bash
bash deploy/init-dev.sh
source .venv/bin/activate
python --version
```

Windows PowerShell:

```powershell
.\deploy\init-dev.ps1
.\.venv\Scripts\Activate.ps1
python --version
```

The scripts create/reuse `.venv`, validate Python and pip, and leave the calling shell unchanged. They do not need activation to run; they invoke the venv interpreter directly. No `.env` file is required or sourced. Repeat safely; an invalid venv fails clearly rather than being deleted. Do not copy a virtual environment between platforms.

## 4. Install dependencies and run tests

`requirements-dev.txt` pins the runtime, build, and test dependencies. The application serves the checked-in MathJax distribution files and fonts. The `--install-browser` and `-InstallBrowser` options obtain the Chromium headless shell pinned by Playwright and its companion FFmpeg binary. The scripts put these under the project's `.venv` and leave the calling environment unchanged. Browser provisioning requires explicit download permission and never installs system libraries.

With approved downloads, install the environment and run every acceptance test.

```bash
bash deploy/init-dev.sh --install --install-browser --allow-downloads --test
```

```powershell
.\deploy\init-dev.ps1 -Install -InstallBrowser -AllowDownloads -Test
```

For offline Python setup, supply a local wheelhouse for the target interpreter and platform. Provision the matching browser separately before running the full suite. The Python installer uses `--no-index` in this mode and installs the viewer editable without build isolation or dependency resolution.

```bash
bash deploy/init-dev.sh --install --wheel-dir /path/to/wheels
.venv/bin/python -m pip check
.venv/bin/python -m pytest -ra -v
```

```powershell
.\deploy\init-dev.ps1 -Install -WheelDir C:\path\to\wheels
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -ra -v
```

The browser tests start temporary servers on loopback and fail if Chromium is missing. They do not download anything. To use an already provisioned, matching Playwright browser cache, set `PLAYWRIGHT_BROWSERS_PATH` to its absolute path before running the tests. `tests/test_routes.py` can run independently for HTTP and filesystem checks. See [Verification](docs/VERIFICATION.md) for full acceptance criteria.

## 5. Run the viewer

Launch from the project root with the synthetic document collection.

```bash
MDVIEWER_DOCUMENT_ROOT="$PWD/tests/fixtures/documents" .venv/bin/kb-mdviewer
```

```powershell
$env:MDVIEWER_DOCUMENT_ROOT = (Resolve-Path 'tests/fixtures/documents').Path
.\.venv\Scripts\kb-mdviewer.exe
```

Open [the local viewer](http://127.0.0.1:8081/). Run under a development account with read-only document access. Use an absolute path to a separate approved document directory when you are ready to browse local documents. The app also supports `python -m kb_mdviewer` through the same venv.

| Environment variable | Default or requirement |
|---|---|
| `MDVIEWER_DOCUMENT_ROOT` | Required absolute directory path |
| `MDVIEWER_HOST` | `127.0.0.1`. The CLI also accepts `::1`. |
| `MDVIEWER_PORT` | `8081` |
| `MDVIEWER_MAX_FILE_BYTES` | `2097152` bytes |
| `MDVIEWER_MAX_TREE_ENTRIES` | `10000` scanned entries per request, including filtered entries |
| `MDVIEWER_MAX_TREE_DEPTH` | `32` subdirectories below the project, configurable from 1 to 64 |
| `MDVIEWER_URL_PREFIX` | Empty. Set `/mdviewer` for the loopback proxy example. |

The optional [Nginx example](deploy/nginx.example.conf) listens on `127.0.0.1:8080` and preserves the mount prefix when forwarding to port `8081`. Set `MDVIEWER_URL_PREFIX=/mdviewer` on the viewer and use `/mdviewer/` for the home page. The mount works directly on the viewer's port as well. The application generates links and asset URLs from the WSGI mount and does not trust forwarded headers.

## 6. Troubleshooting

- Missing venv/pip: install the OS prerequisites with human approval, then rerun initialization.
- Invalid `.venv`: investigate interpreter paths, preserve any user files, and recreate only with operator approval.
- Missing wheels or browser: supply local artifacts or use the explicit download options after approval. If browser system libraries are missing, have the operator provide a compatible environment.
- Port conflicts: choose an available loopback port. Do not change unrelated services.
