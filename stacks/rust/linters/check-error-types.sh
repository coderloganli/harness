#!/usr/bin/env bash
# Linter: Error Types Check (Rust)
# Ensures the shared crate uses thiserror only — anyhow is forbidden in libraries.

set -euo pipefail

ERRORS=0

if [ -d "services/shared/src" ]; then
    while IFS= read -r match; do
        if [ -n "$match" ]; then
            echo "❌ anyhow usage found in shared crate: $match"
            ERRORS=$((ERRORS + 1))
        fi
    done < <(grep -rn 'anyhow::' services/shared/src/ 2>/dev/null | grep -v '#\[cfg(test)\]' | grep -v '// allow-anyhow' || true)

    if [ -f "services/shared/Cargo.toml" ]; then
        if grep -qE '^anyhow\s*=' services/shared/Cargo.toml 2>/dev/null || \
           grep -qE '^anyhow\s*=\s*\{' services/shared/Cargo.toml 2>/dev/null; then
            echo "❌ services/shared/Cargo.toml lists anyhow as a dependency."
            ERRORS=$((ERRORS + 1))
        fi
    fi
fi

if [ "$ERRORS" -gt 0 ]; then
    echo ""
    echo "   REMEDIATION: shared crate is a library (Layer 0-2) and MUST use thiserror"
    echo "   for all error types. anyhow is only allowed in api/worker (Layer 3-4)."
    echo "   Define concrete error enums with #[derive(thiserror::Error)]."
    echo ""
    echo "Error types check failed with $ERRORS error(s)."
    exit 1
fi

echo "✅ Error types check passed."
