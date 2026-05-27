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

echo "==> Installing lint dependencies..."
pip install $PIP_FLAGS black isort pylint pyright 2>&1 | tail -1

echo "==> Running black..."
black --target-version py313 src/

echo "==> Running isort..."
python3 -m isort src/

echo "==> Running pyright..."
pyright src/

echo "==> Running pylint..."
pylint src/

echo "==> All linters passed!"
