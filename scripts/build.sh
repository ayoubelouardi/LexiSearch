#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
VENV_DIR="$PROJECT_DIR/.venv"

if [ ! -d "$VENV_DIR" ]; then
    echo "Error: .venv not found. Run 'python3 -m venv .venv && pip install -e .' first."
    exit 1
fi

source "$VENV_DIR/bin/activate"

PIP_FLAGS="--quiet --break-system-packages"

echo "==> Installing build dependencies..."
pip install $PIP_FLAGS pyinstaller 2>&1 | tail -1

BUILD_DIR="$PROJECT_DIR/dist"
rm -rf "$BUILD_DIR"

echo "==> Building with PyInstaller..."
pyinstaller \
    --name lexisearch \
    --onefile \
    --add-data "src/data/dictionary.db:src/data" \
    src/__main__.py

echo "==> Binary built at: $BUILD_DIR/lexisearch"
ls -lh "$BUILD_DIR/lexisearch"
