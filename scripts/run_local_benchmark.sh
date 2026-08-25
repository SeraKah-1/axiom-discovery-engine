#!/usr/bin/env bash
# Runs the local benchmark discovery pipeline and generates JSONL events
set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="${PROJECT_ROOT}:${PYTHONPATH}"

echo "🚀 Running Autonomous Theorem Discovery Engine Locally..."
python3 "${PROJECT_ROOT}/runners/local_runner.py" "$@"
