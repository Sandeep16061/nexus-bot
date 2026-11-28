#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

if [[ -f "/Users/sandeep/Desktop/hack/.venv/bin/activate" ]]; then
    source "/Users/sandeep/Desktop/hack/.venv/bin/activate"
elif [[ -f ".venv/bin/activate" ]]; then
    source ".venv/bin/activate"
fi

PORT="${PORT:-8501}"
echo "⚡ Launching MultiAgent RAG on http://localhost:${PORT}..."
streamlit run app.py --server.port "${PORT}" --server.headless true
