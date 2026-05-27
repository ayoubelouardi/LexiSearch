#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=========================================="
echo "  LexiSearch - Run All Checks Locally"
echo "=========================================="
echo ""

echo "[1/3] Running linters..."
bash "$SCRIPT_DIR/lint.sh"
echo ""

echo "[2/3] Running benchmarks..."
bash "$SCRIPT_DIR/benchmark.sh"
echo ""

echo "[3/3] Building binary..."
bash "$SCRIPT_DIR/build.sh"
echo ""

echo "=========================================="
echo "  All checks passed!"
echo "=========================================="
