#!/usr/bin/env bash
# Linter: Import Boundaries Check (Next.js / TypeScript)
# Ensures frontend code does not directly import backend code.

set -euo pipefail

ERRORS=0

if [ ! -d "apps" ]; then
    echo "✅ Import boundaries check passed (apps/ directory not found, skipping)."
    exit 0
fi

# Check for imports of backend paths in frontend code
while IFS= read -r match; do
    if [ -n "$match" ]; then
        echo "❌ Backend import in frontend: $match"
        ERRORS=$((ERRORS + 1))
    fi
done < <(grep -rn --include='*.ts' --include='*.tsx' -E "from\s*['\"].*\b(services/|shared/src/)" apps/ 2>/dev/null || true)

# Also check for CommonJS require
while IFS= read -r match; do
    if [ -n "$match" ]; then
        echo "❌ Backend require in frontend: $match"
        ERRORS=$((ERRORS + 1))
    fi
done < <(grep -rn --include='*.ts' --include='*.tsx' -E "require\s*\(\s*['\"].*\b(services/|shared/src/)" apps/ 2>/dev/null || true)

if [ "$ERRORS" -gt 0 ]; then
    echo ""
    echo "   REMEDIATION: Frontend code (apps/) MUST NOT directly import backend types."
    echo "   - Do NOT import from 'services/' or 'shared/src/' paths."
    echo "   - Use the API client to fetch data from the backend instead."
    echo "   - If you need shared types, define them in a dedicated frontend types package"
    echo "     or generate them from the API schema."
    echo ""
    echo "Import boundaries check failed with $ERRORS error(s)."
    exit 1
fi

echo "✅ Import boundaries check passed."
