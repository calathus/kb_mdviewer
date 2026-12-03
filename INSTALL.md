# Development installation

## 1. Prerequisites

Python 3.10+ with venv and pip, Git, and (later) a browser/test runner for the Stage 1 browser checks. No Pandoc/XeLaTeX or system web server is needed. Do not install OS packages automatically from the development scripts.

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

## 4. Dependency installation and testing (after S001 implements the package)

The starter deliberately does not provide a fictitious dependency lock. The agent must create `requirements-dev.txt` with pinned versions for runtime, development, build and test tools, without direct network URLs or VCS dependencies, and align pyproject metadata. Locally bundle and license math assets. Browser provisioning is a separate explicit step to be documented by the agent after selecting the test runner. Do not silently download browsers or math assets on test invocation.

After the manifest exists, install from local wheels (or already installed dependencies), then test:

```bash
bash deploy/init-dev.sh --install --wheel-dir /path/to/wheels --test
```

```powershell
.\deploy\init-dev.ps1 -Install -WheelDir C:\path\to\wheels -Test
```

With explicit human approval to download Python dependencies:

```bash
bash deploy/init-dev.sh --install --allow-downloads --test
```

```powershell
.\deploy\init-dev.ps1 -Install -AllowDownloads -Test
```

The scripts use `pip install -r requirements-dev.txt`, then install the local package editable without build isolation or dependency resolution. Pin build tools in the manifest. Without the online option pip uses `--no-index`; a local wheel directory is optional. The scripts refuse `--test`/`-Test` before the manifest exists. A test failure is propagated. This is not a network sandbox; use OS controls if strict network isolation is required. The manifest is trusted project input. No pip upgrade, system install or production service changes.

## 5. Run the viewer (pending S001)

S001 must replace this pending section with actual tested launch commands. Use `MDVIEWER_DOCUMENT_ROOT` pointing to the absolute path of `tests/fixtures/documents/`; recommended loopback host `127.0.0.1` and proposed port `8081`. Never serve the Git checkout as the document root. No authentication or public deployment in Stage 1.

Once implementation exists, document exact package entry point and `python -m pytest` plus browser provisioning/verification. Do not treat these pending instructions as evidence of a working service.

## 6. Troubleshooting

- Missing venv/pip: install the OS prerequisites with human approval, then rerun initialization.
- Invalid `.venv`: investigate interpreter paths, preserve any user files, and recreate only with operator approval.
- Missing manifest or wheels: finish dependency definition or supply local wheels; obtain explicit approval before downloads.
- Browser checks unavailable: record NOT RUN with reason; do not mark Stage 1 complete.
- Port conflicts: choose an available loopback port. Do not change unrelated services.
