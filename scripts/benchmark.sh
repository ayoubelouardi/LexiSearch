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

echo "==> Running benchmarks..."
python3 "$PROJECT_DIR/benchmarks/run_benchmarks.py"

echo "==> Benchmarks complete!"
