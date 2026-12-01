#!/usr/bin/env bash
# Launch the agent locally for aeval testing.
# Fill in your AICORE_* values below (this file is git-ignored).

# aeval local/test mode — use mock MCP tools from mcp-mock.json (F-014 fix)
export IBD_TESTING="${IBD_TESTING:-1}"

export AICORE_CLIENT_ID="${AICORE_CLIENT_ID:-sb-d432fac8-527b-48cb-920e-8905e747f963!b1496208|xsuaa_std!b318061}"
export AICORE_CLIENT_SECRET="${AICORE_CLIENT_SECRET:-f93c3ace-07be-4ae2-8c7a-bb2dde79bcd7$xtoBaJRA_TPc8-2rDY1RmExf2PrUL4Re2mBV-qyZwmQ=}"
export AICORE_AUTH_URL="${AICORE_AUTH_URL:-https://intent-based-development.authentication.eu12.hana.ondemand.com}"
export AICORE_BASE_URL="${AICORE_BASE_URL:-https://api.ai.intprod-eu12.eu-central-1.aws.ml.hana.ondemand.com}"
export AICORE_RESOURCE_GROUP="${AICORE_RESOURCE_GROUP:-default}"
export AICORE_DEPLOYMENT_ID="${AICORE_DEPLOYMENT_ID:-}"

# MLflow OTEL export — traces go to the local MLflow server
export OTEL_EXPORTER_OTLP_ENDPOINT="http://localhost:3333"
export OTEL_EXPORTER_OTLP_TRACES_HEADERS="x-mlflow-experiment-id=${MLFLOW_EXPERIMENT_ID:-1}"
export OTEL_EXPORTER_OTLP_PROTOCOL="http/protobuf"

# Anchor to the script's own directory — interpreter resolved BEFORE cd app/
ASSET_DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -x "$ASSET_DIR/.venv/bin/python" ]; then
  PY="$ASSET_DIR/.venv/bin/python"
else
  PY="python3"
fi

export HOST="${HOST:-0.0.0.0}"
export PORT="${PORT:-5000}"
# A bare hostname that doesn't resolve causes uvicorn bind failure (Errno 8).
case "$HOST" in
  0.0.0.0|127.0.0.1|localhost) ;;
  *) python3 -c "import socket,sys; socket.gethostbyname(sys.argv[1])" "$HOST" 2>/dev/null \
       || { echo "start.sh: HOST='$HOST' does not resolve — binding 0.0.0.0 instead" >&2; export HOST="0.0.0.0"; } ;;
esac

cd "$ASSET_DIR/app"
exec "$PY" main.py --host "$HOST" --port "$PORT"
