#!/usr/bin/env bash
# Linter: SQL Location Check (Rust + sqlx)
# Ensures all SQL queries (sqlx::query) only appear in the shared/db layer.
# API and Worker must call shared/db functions, never write SQL directly.

set -euo pipefail

ERRORS=0

# Check api source for direct SQL usage
if [ -d "services/api/src" ]; then
    while IFS= read -r match; do
        if [ -n "$match" ]; then
            echo "❌ Direct SQL found in api service: $match"
            ERRORS=$((ERRORS + 1))
        fi
    done < <(grep -rn 'sqlx::query\|sqlx::raw_sql\|sqlx::Execute' services/api/src/ 2>/dev/null | grep -v '#\[cfg(test)\]' | grep -v '// allow-sql' || true)
fi

# Check worker source for direct SQL usage
if [ -d "services/worker/src" ]; then
    while IFS= read -r match; do
        if [ -n "$match" ]; then
            echo "❌ Direct SQL found in worker service: $match"
            ERRORS=$((ERRORS + 1))
        fi
    done < <(grep -rn 'sqlx::query\|sqlx::raw_sql\|sqlx::Execute' services/worker/src/ 2>/dev/null | grep -v '#\[cfg(test)\]' | grep -v '// allow-sql' || true)
fi

if [ "$ERRORS" -gt 0 ]; then
    echo ""
    echo "   REMEDIATION: All SQL queries MUST be in shared/src/db/."
    echo "   Create a function in shared/src/db/<entity>.rs, then call it from api/worker."
    echo ""
    echo "SQL location check failed with $ERRORS error(s)."
    exit 1
fi

echo "✅ SQL location check passed."
