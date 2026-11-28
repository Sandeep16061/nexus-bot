#!/usr/bin/env bash
# =====================================================================
# Launch Script for Agentic Avenger (Chat-Only Deep Agent Interface)
# =====================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

cd "${WORKSPACE_ROOT}"

# Activate virtual environment if present
if [[ -f ".venv/bin/activate" ]]; then
    source ".venv/bin/activate"
fi

PORT="${AVENGER_PORT:-8502}"
echo "⚡ Launching Agentic Avenger on port ${PORT}..."
streamlit run agentic_avenger/app.py --server.port "${PORT}" --server.headless true
