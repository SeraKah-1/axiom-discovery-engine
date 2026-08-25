#!/usr/bin/env bash
# Package script to bundle axiom discovery engine payload for Kaggle CLI push.
set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PAYLOAD_DIR="${PROJECT_ROOT}/kaggle_payload"

echo "📦 Packaging Axiom Discovery Engine for Kaggle..."
rm -rf "${PAYLOAD_DIR}"
mkdir -p "${PAYLOAD_DIR}"

# Copy necessary source modules
cp -r "${PROJECT_ROOT}/core" "${PAYLOAD_DIR}/"
cp -r "${PROJECT_ROOT}/prover" "${PAYLOAD_DIR}/"
cp -r "${PROJECT_ROOT}/benchmark" "${PAYLOAD_DIR}/"
cp -r "${PROJECT_ROOT}/runners" "${PAYLOAD_DIR}/"
cp "${PROJECT_ROOT}/runners/kaggle_runner.py" "${PAYLOAD_DIR}/main.py"
cp "${PROJECT_ROOT}/kernel-metadata.json" "${PAYLOAD_DIR}/"

echo "✅ Payload bundled at: ${PAYLOAD_DIR}"
echo ""
echo "To push to Kaggle Cloud GPU T4:"
echo "   kaggle kernels push -p ${PAYLOAD_DIR}"
