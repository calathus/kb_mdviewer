#!/usr/bin/env bash
# Local development bootstrap only. No system or production changes.
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
cd "$ROOT"
install=0; online=0; test=0; wheels=""
fail() { printf 'init-dev: %s\n' "$*" >&2; exit 1; }
while (($#)); do
  case "$1" in
    --install) install=1;;
    --allow-downloads) online=1;;
    --test) test=1;;
    --wheel-dir) [[ $# -ge 2 ]] || fail 'missing wheel directory'; wheels=$2; shift;;
    -h|--help) echo 'Usage: bash deploy/init-dev.sh [--install] [--allow-downloads] [--wheel-dir PATH] [--test]'; exit 0;;
    *) fail "unknown option: $1";;
  esac
  shift
done
[[ $EUID -ne 0 ]] || fail 'run as an ordinary development user, not root'
[[ -f pyproject.toml ]] || fail 'not a project checkout'
[[ $online == 0 && -z $wheels || $install == 1 ]] || fail 'download and wheel options require --install'
if [[ $install == 1 || $test == 1 ]]; then
  [[ -f requirements-dev.txt ]] || fail 'requirements-dev.txt not yet defined; complete S001 dependency setup'
fi
if [[ ! -e .venv && ! -L .venv ]]; then
  command -v python3 >/dev/null || fail 'Python 3.10+ required'
  python3 -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"'
  python3 -m venv .venv
fi
PY="$ROOT/.venv/bin/python"
[[ -x "$PY" ]] || fail 'existing .venv is invalid; inspect it, do not overwrite it'
"$PY" -c 'import sys; assert sys.version_info >= (3,10) and sys.prefix != sys.base_prefix, "Python 3.10+ venv required"; print(sys.executable, sys.version.split()[0])'
"$PY" -m pip --version
if [[ $install == 1 ]]; then
  opts=()
  [[ $online == 1 ]] || opts+=(--no-index)
  if [[ -n $wheels ]]; then [[ -d $wheels ]] || fail 'wheel directory not found'; opts+=(--find-links "$wheels"); fi
  "$PY" -m pip --disable-pip-version-check install "${opts[@]}" -r requirements-dev.txt
  "$PY" -m pip --disable-pip-version-check install "${opts[@]}" --no-build-isolation --no-deps -e .
fi
if [[ $test == 1 ]]; then "$PY" -m pytest; fi
printf 'Development environment available at %s\n' "$ROOT/.venv"
if [[ ! -f requirements-dev.txt ]]; then echo 'Bootstrap only: dependency manifest and viewer are pending S001.'; fi
