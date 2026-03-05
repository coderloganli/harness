#!/usr/bin/env bash
# Linter: Dependency Direction Check (Rust Workspace)
# Ensures layered architecture is not violated:
#   - shared MUST NOT depend on api or worker
#   - api MUST NOT depend on worker
#   - worker MUST NOT depend on api
#
# TODO: Adjust crate names to match your project.

set -euo pipefail

ERRORS=0

# --- Configuration: adjust crate names ---
SHARED_CRATE="shared"          # e.g. "myapp-shared"
API_CRATE="api"                # e.g. "myapp-api"
WORKER_CRATE="worker"          # e.g. "myapp-worker"
# -----------------------------------------

# Check shared crate does not depend on api or worker
if [ -f "services/$SHARED_CRATE/Cargo.toml" ]; then
    if grep -qE "$API_CRATE|$WORKER_CRATE|path\s*=\s*\"\.\./api\"|path\s*=\s*\"\.\./worker\"" "services/$SHARED_CRATE/Cargo.toml" 2>/dev/null; then
        echo "❌ services/$SHARED_CRATE/Cargo.toml depends on api or worker."
        echo "   REMEDIATION: shared is Layer 0-2 and MUST NOT depend on Layer 3+ crates."
        echo "   Move the relevant logic to api/src/services/ or worker/src/jobs/ instead."
        ERRORS=$((ERRORS + 1))
    fi
fi

# Check api crate does not depend on worker
if [ -f "services/$API_CRATE/Cargo.toml" ]; then
    if grep -qE "$WORKER_CRATE|path\s*=\s*\"\.\./worker\"" "services/$API_CRATE/Cargo.toml" 2>/dev/null; then
        echo "❌ services/$API_CRATE/Cargo.toml depends on worker."
        echo "   REMEDIATION: api and worker are peers at Layer 3-4. They communicate via"
        echo "   the database task queue, not direct dependencies."
        ERRORS=$((ERRORS + 1))
    fi
fi

# Check worker crate does not depend on api
if [ -f "services/$WORKER_CRATE/Cargo.toml" ]; then
    if grep -qE "$API_CRATE|path\s*=\s*\"\.\./api\"" "services/$WORKER_CRATE/Cargo.toml" 2>/dev/null; then
        echo "❌ services/$WORKER_CRATE/Cargo.toml depends on api."
        echo "   REMEDIATION: api and worker are peers at Layer 3-4. They communicate via"
        echo "   the database task queue, not direct dependencies."
        ERRORS=$((ERRORS + 1))
    fi
fi

# Check shared source files don't import api/worker modules
if [ -d "services/$SHARED_CRATE/src" ]; then
    if grep -rqE "use\s+(${API_CRATE//-/_}|${WORKER_CRATE//-/_})" "services/$SHARED_CRATE/src/" 2>/dev/null; then
        echo "❌ services/$SHARED_CRATE/src/ contains imports from api or worker."
        echo "   REMEDIATION: shared crate must not reference api or worker modules."
        ERRORS=$((ERRORS + 1))
    fi
fi

if [ "$ERRORS" -gt 0 ]; then
    echo ""
    echo "Dependency direction check failed with $ERRORS error(s)."
    exit 1
fi

echo "✅ Dependency direction check passed."
