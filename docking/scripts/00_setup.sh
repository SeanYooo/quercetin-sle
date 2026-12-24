#!/usr/bin/env bash
# Create the Python environment and fetch the AutoDock Vina binary.
# Run from the repository root:  bash docking/scripts/00_setup.sh
set -euo pipefail

VINA_VERSION="1.2.7"
VINA_SHA256="9f44ccbb163223613283a75d0be53235d9e63f4da08292cb7196144f9838b7f9"
PYTHON_BIN="${PYTHON_BIN:-python3.14}"

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

echo "==> Creating virtualenv at .venv (interpreter: $PYTHON_BIN)"
"$PYTHON_BIN" -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt

echo "==> Checking for Open Babel"
if ! command -v obabel >/dev/null 2>&1; then
  echo "ERROR: 'obabel' not found on PATH."
  echo "  macOS:  brew install open-babel      (tested with 3.2.1)"
  echo "  Debian: apt-get install openbabel"
  exit 1
fi
obabel -V

echo "==> Fetching AutoDock Vina ${VINA_VERSION}"
mkdir -p tools
case "$(uname -s)" in
  Darwin) ASSET="vina_${VINA_VERSION}_mac_x86_64" ;;
  Linux)  ASSET="vina_${VINA_VERSION}_linux_x86_64" ;;
  *) echo "Unsupported OS: $(uname -s). Build Vina from source and place it at tools/vina."; exit 1 ;;
esac

curl -sSL -o tools/vina \
  "https://github.com/ccsb-scripps/AutoDock-Vina/releases/download/v${VINA_VERSION}/${ASSET}"
chmod +x tools/vina

if [ "$(uname -s)" = "Darwin" ]; then
  GOT="$(shasum -a 256 tools/vina | awk '{print $1}')"
  if [ "$GOT" != "$VINA_SHA256" ]; then
    echo "ERROR: checksum mismatch for tools/vina"
    echo "  expected $VINA_SHA256"
    echo "  got      $GOT"
    exit 1
  fi
  echo "    checksum OK"
  # The macOS release asset is x86_64 only; Apple Silicon runs it under Rosetta 2.
  if [ "$(uname -m)" = "arm64" ]; then
    echo "    note: running the x86_64 binary under Rosetta 2 (softwareupdate --install-rosetta)"
  fi
fi

./tools/vina --version
echo "==> Setup complete."
