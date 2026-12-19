#!/usr/bin/env bash
# Start the offline local web demo. Override PORT to change the port.
set -euo pipefail
cd "$(dirname "$0")/.."
PORT="${PORT:-8000}"
PYTHONPATH=. python3 -m reflectwell demo --port "$PORT"
