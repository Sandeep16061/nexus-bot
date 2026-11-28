"""Nexus Box Root Application Entry Point."""

import importlib.util
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
RAG_DIR = ROOT_DIR / "MultiAgent_RAG_Gemini"
AVENGER_DIR = ROOT_DIR / "agentic_avenger"

# Ensure directories are in sys.path
for p in (str(RAG_DIR), str(AVENGER_DIR), str(ROOT_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

# Set working directory to MultiAgent_RAG_Gemini so relative persistence paths resolve cleanly
os.chdir(str(RAG_DIR))

# Unambiguously load MultiAgent_RAG_Gemini/app.py as nexus_box_main
target_app_path = RAG_DIR / "app.py"
spec = importlib.util.spec_from_file_location("nexus_box_main", str(target_app_path))
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load spec from {target_app_path}")

nexus_box_module = importlib.util.module_from_spec(spec)
sys.modules["nexus_box_main"] = nexus_box_module
spec.loader.exec_module(nexus_box_module)

if hasattr(nexus_box_module, "main"):
    nexus_box_module.main()
