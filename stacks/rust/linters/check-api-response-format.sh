#!/usr/bin/env bash
# Linter: API Response Format Check (Rust + Axum)
# Ensures all API route handlers use ApiResponse<T> instead of raw Json<T>.

set -euo pipefail

ERRORS=0
ROUTES_DIR="services/api/src/routes"

if [ ! -d "$ROUTES_DIR" ]; then
    echo "✅ API response format check passed (routes directory not found, skipping)."
    exit 0
fi

for route_file in "$ROUTES_DIR"/*.rs; do
    [ -f "$route_file" ] || continue
    name=$(basename "$route_file")
    [ "$name" = "mod.rs" ] && continue

    while IFS= read -r match; do
        if [ -n "$match" ]; then
            if ! echo "$match" | grep -q 'ApiResponse'; then
                echo "❌ Raw Json response in $match"
                ERRORS=$((ERRORS + 1))
            fi
        fi
    done < <(grep -n '->.*Json<' "$route_file" 2>/dev/null | grep -v 'ApiResponse' | grep -v '#\[cfg(test)\]' | grep -v '// allow-raw-json' || true)

    while IFS= read -r match; do
        if [ -n "$match" ]; then
            echo "❌ Manual JSON construction in $match"
            ERRORS=$((ERRORS + 1))
        fi
    done < <(grep -n 'serde_json::json!' "$route_file" 2>/dev/null | grep -v '#\[cfg(test)\]' | grep -v '// allow-raw-json' || true)
done

if [ "$ERRORS" -gt 0 ]; then
    echo ""
    echo "   REMEDIATION: All API route handlers MUST return ApiResponse<T>."
    echo "   Do NOT construct raw Json<serde_json::Value> or use serde_json::json!."
    echo ""
    echo "API response format check failed with $ERRORS error(s)."
    exit 1
fi

echo "✅ API response format check passed."
