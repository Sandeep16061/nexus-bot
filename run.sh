#!/usr/bin/env bash
# =====================================================================
# Nexus Box - Unified Multimodal Intelligence & Deep Agent Launcher
# =====================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

if [[ -f "/Users/sandeep/Desktop/hack/.venv/bin/activate" ]]; then
    source "/Users/sandeep/Desktop/hack/.venv/bin/activate"
elif [[ -f "MultiAgent_RAG_Gemini/.venv/bin/activate" ]]; then
    source "MultiAgent_RAG_Gemini/.venv/bin/activate"
fi

PORT="${PORT:-8501}"
echo "⚡ Launching Nexus Box on http://localhost:${PORT}..."
streamlit run app.py --server.port "${PORT}" --server.headless true
