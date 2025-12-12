#!/bin/sh

# Debug logging
exec 2>/tmp/wikidata_mcp_debug.log
set -x

BASE_PATH=$(dirname "$0")
echo "BASE_PATH: $BASE_PATH"
echo "Activating venv..."

source "$BASE_PATH/.venv/bin/activate"
echo "Venv activated, running server..."

python "$BASE_PATH/server.py"
echo "Server exited"

deactivate
echo "Done"
