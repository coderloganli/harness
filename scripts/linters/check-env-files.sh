#!/usr/bin/env bash
# Linter: Environment File Check
# Ensures no .env files are committed to the repository.
# Only .env.example files are allowed.

set -euo pipefail

ERRORS=0

# Find .env files (excluding .env.example and .git directory)
while IFS= read -r file; do
    if [ -n "$file" ]; then
        echo "❌ Found environment file: $file"
        echo "   REMEDIATION: .env files contain secrets and MUST NOT be committed."
        echo "   - Remove this file from tracking: git rm --cached $file"
        echo "   - Add it to .gitignore"
        echo "   - Use .env.example to provide a template without real values."
        ERRORS=$((ERRORS + 1))
    fi
done < <(find . -name '.env' -o -name '.env.local' -o -name '.env.production' -o -name '.env.*.local' 2>/dev/null | grep -v '.git/' | grep -v '.env.example' || true)

if [ "$ERRORS" -gt 0 ]; then
    echo ""
    echo "Environment file check failed with $ERRORS error(s)."
    exit 1
fi

echo "✅ Environment file check passed."
