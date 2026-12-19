#!/usr/bin/env bash
# Run the CLI against a couple of bundled sample statements.
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH=. python3 -m reflectwell classify "I can't afford groceries this week and the fridge is empty"
echo
PYTHONPATH=. python3 -m reflectwell classify "My elderly parent needs help with meals and daily chores"
