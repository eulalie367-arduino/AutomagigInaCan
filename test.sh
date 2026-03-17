#!/usr/bin/env bash
# test.sh — Validate the claude worktree: syntax checks, dependency checks, and pytest.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXIT_CODE=0

echo "=== Python Syntax Validation ==="
for pyfile in "$SCRIPT_DIR"/*.py; do
    if [ -f "$pyfile" ]; then
        if python3 -c "import ast; ast.parse(open('$pyfile').read())" 2>/dev/null; then
            echo "  PASS: $(basename "$pyfile")"
        else
            echo "  FAIL: $(basename "$pyfile")"
            EXIT_CODE=1
        fi
    fi
done

echo ""
echo "=== Dependency Check ==="
MISSING_DEPS=0
for dep in anthropic google-generativeai; do
    if python3 -c "import importlib; importlib.import_module('${dep//-/_}')" 2>/dev/null; then
        echo "  OK: $dep"
    else
        echo "  MISSING: $dep (optional, needed for race execution)"
    fi
done

for dep in pytest; do
    if python3 -c "import $dep" 2>/dev/null; then
        echo "  OK: $dep"
    else
        echo "  MISSING: $dep (required for tests)"
        MISSING_DEPS=1
    fi
done

echo ""
echo "=== Pytest ==="
if [ -d "$SCRIPT_DIR/tests" ] && [ "$MISSING_DEPS" -eq 0 ]; then
    if python3 -m pytest "$SCRIPT_DIR/tests" -v; then
        echo "  All tests passed."
    else
        echo "  Some tests failed."
        EXIT_CODE=1
    fi
elif [ "$MISSING_DEPS" -ne 0 ]; then
    echo "  Skipped: pytest not installed."
    EXIT_CODE=1
else
    echo "  Skipped: no tests/ directory found."
fi

echo ""
if [ "$EXIT_CODE" -eq 0 ]; then
    echo "All checks passed."
else
    echo "Some checks failed."
fi

exit $EXIT_CODE
