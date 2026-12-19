#!/usr/bin/env bash
# Run the held-out evaluation split and print the accuracy report.
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH=. python3 -m reflectwell evaluate
