#!/usr/bin/env bash
# Observability stack management script.
# Usage: bash harness/scripts/observability.sh <command> [args]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HARNESS_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
COMPOSE_FILE="$HARNESS_DIR/observability/docker-compose.yml"
PROJECT_NAME="harness-obs"

VM_URL="http://localhost:8428"
VL_URL="http://localhost:9428"
VT_URL="http://localhost:10428"

usage() {
    echo "Usage: bash harness/scripts/observability.sh <command> [args]"
    echo ""
    echo "Commands:"
    echo "  up              Start the observability stack"
    echo "  down            Stop the observability stack"
    echo "  status          Show running containers"
    echo "  query-logs      <logql>    Query logs via VictoriaLogs"
    echo "  query-metrics   <promql>   Query metrics via VictoriaMetrics"
    echo "  query-traces    <traceql>  Query traces via VictoriaTraces"
    echo "  clean           Remove all data volumes"
    exit 1
}

cmd_up() {
    echo "Starting observability stack..."
    docker compose -f "$COMPOSE_FILE" -p "$PROJECT_NAME" up -d
    echo ""
    echo "Stack is running. Endpoints:"
    echo "  VictoriaMetrics: $VM_URL"
    echo "  VictoriaLogs:    $VL_URL"
    echo "  VictoriaTraces:  $VT_URL"
    echo "  OTel Collector:  localhost:4317 (gRPC), localhost:4318 (HTTP)"
    echo "  Vector:          http://localhost:8686"
}

cmd_down() {
    echo "Stopping observability stack..."
    docker compose -f "$COMPOSE_FILE" -p "$PROJECT_NAME" down
}

cmd_status() {
    docker compose -f "$COMPOSE_FILE" -p "$PROJECT_NAME" ps
}

cmd_query_logs() {
    local query="${1:?Usage: query-logs <logql>}"
    shift
    local limit="${1:-100}"
    curl -sS --fail-with-body "${VL_URL}/select/logsql/query" \
        --data-urlencode "query=${query}" \
        --data-urlencode "limit=${limit}" | \
        python3 -m json.tool 2>/dev/null || cat
}

cmd_query_metrics() {
    local query="${1:?Usage: query-metrics <promql>}"
    curl -sS --fail-with-body "${VM_URL}/api/v1/query" \
        --data-urlencode "query=${query}" | \
        python3 -m json.tool 2>/dev/null || cat
}

cmd_query_traces() {
    local query="${1:?Usage: query-traces <traceql>}"
    curl -sS --fail-with-body "${VT_URL}/api/traces" \
        --data-urlencode "query=${query}" | \
        python3 -m json.tool 2>/dev/null || cat
}

cmd_clean() {
    echo "Stopping stack and removing data..."
    docker compose -f "$COMPOSE_FILE" -p "$PROJECT_NAME" down -v
    rm -rf "$HARNESS_DIR/observability/.data"
    echo "Data cleaned."
}

# ─── Main ──────────────────────────────────────────────────

if [ $# -lt 1 ]; then
    usage
fi

case "$1" in
    up)             cmd_up ;;
    down)           cmd_down ;;
    status)         cmd_status ;;
    query-logs)     shift; cmd_query_logs "$@" ;;
    query-metrics)  shift; cmd_query_metrics "$@" ;;
    query-traces)   shift; cmd_query_traces "$@" ;;
    clean)          cmd_clean ;;
    *)              usage ;;
esac
