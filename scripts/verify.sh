#!/usr/bin/env bash
# One-command verification: run the unit test suite and evaluation report.
# Exits 0 only when tests pass and the evaluation report is consistent.
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH=. python3 scripts/verify.py
