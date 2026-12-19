#!/usr/bin/env bash
# Start the interactive multi-turn dialogue in the terminal.
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH=. python3 -m reflectwell chat
