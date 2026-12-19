#!/usr/bin/env bash
# Run the full ReflectWell test suite.
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH=. python3 -m unittest discover -s tests -v
