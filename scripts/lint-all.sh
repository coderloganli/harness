#!/usr/bin/env bash
# Run all custom linters.
# This is the single entry point for harness checks.
# CI runs this before any build/test steps.
#
# New linters: just drop a .sh or .py file into scripts/linters/ — auto-discovered.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LINTER_DIR="$SCRIPT_DIR/linters"

echo "=========================================="
echo "  Harness Checks"
echo "=========================================="
echo ""

# Detect Python executable (python3 preferred, fallback to python).
# On Windows, python3 may be a Microsoft Store stub that doesn't actually work,
# so we verify the interpreter can run before selecting it.
# Ensure Python uses UTF-8 output (avoids UnicodeEncodeError on Windows with GBK).
export PYTHONUTF8=1

PYTHON=""
for candidate in python3 python; do
    if command -v "$candidate" &>/dev/null && "$candidate" -c "import sys" &>/dev/null; then
        PYTHON="$candidate"
        break
    fi
done

if [ -z "$PYTHON" ]; then
    echo "ERROR: No Python interpreter found (tried python3, python)."
    exit 1
fi

TOTAL_ERRORS=0

# Run shell linters
for linter in "$LINTER_DIR"/*.sh; do
    if [ -f "$linter" ]; then
        name=$(basename "$linter" .sh)
        echo "--- Running: $name ---"
        if ! bash "$linter"; then
            TOTAL_ERRORS=$((TOTAL_ERRORS + 1))
        fi
        echo ""
    fi
done

# Run Python linters
for linter in "$LINTER_DIR"/*.py; do
    if [ -f "$linter" ]; then
        name=$(basename "$linter" .py)
        echo "--- Running: $name ---"
        if ! $PYTHON "$linter"; then
            TOTAL_ERRORS=$((TOTAL_ERRORS + 1))
        fi
        echo ""
    fi
done

# Run schema validation scripts
VALIDATION_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/schemas/validation"
for linter in "$VALIDATION_DIR"/*.py; do
    if [ -f "$linter" ]; then
        name=$(basename "$linter" .py)
        echo "--- Running: $name ---"
        if ! $PYTHON "$linter"; then
            TOTAL_ERRORS=$((TOTAL_ERRORS + 1))
        fi
        echo ""
    fi
done

echo "=========================================="
if [ "$TOTAL_ERRORS" -gt 0 ]; then
    echo "  ❌ $TOTAL_ERRORS linter(s) failed."
    echo "=========================================="
    exit 1
fi

echo "  ✅ All harness checks passed."
echo "=========================================="
