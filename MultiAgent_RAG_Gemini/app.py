"""Nexus Bot: Autonomous Multimodal Intelligence & Deep Agent Grid.

Glossy Dark Glassmorphic UI with Peaceful Ambient Colors, Full-Width Edge-to-Edge Cover,
and Custom Vector Logo anchored in the top Taskbar (Left Side).
"""

import os
import sys
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

# Setup sys.path for both modules
CURRENT_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = CURRENT_DIR.parent
AVENGER_DIR = WORKSPACE_DIR / "agentic_avenger"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(AVENGER_DIR) not in sys.path:
    sys.path.insert(0, str(AVENGER_DIR))

# Import Multimodal RAG modules
from backend.agent.graph import run_agent
from backend.auth import create_user, get_user, init_auth_db, list_users, verify_user
from backend.config import settings
from backend.ingestion.ingest_file import ingest_file
from backend.ingestion.router import supported_extensions
from backend.memory.manager import ConversationMemory
from backend.memory.store import MEMORY_KINDS, get_memory_store
from backend.store.vector_store import VectorStore

# Import Agentic Avenger modules
try:
    from agent import ExecutionStep, execute_avenger_pipeline
except Exception:
    ExecutionStep = None
    execute_avenger_pipeline = None


# Page configuration with full wide layout (removes left/right spaces)
st.set_page_config(
    page_title="Nexus Bot | Autonomous AI & Deep Agent Grid",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

SOURCE_BADGE = {
    "Knowledge Base": "blue",
    "Internet": "orange",
    "Both": "green",
}
MODALITY_LABEL = {
    "pdf": "PDF",
    "image": "Image",
    "audio": "Audio",
    "video": "Video",
    "web": "Web",
}
MEMORY_LABEL = {
    "episodic": "Episodic",
    "semantic": "Semantic",
    "procedural": "Procedural",
    "reflection": "Self-reflection",
}

EXAMPLES = (
    "Summarise key contributions of this document",
    "Which section explains the system benchmarks?",
    "Extract actionable takeaways and numbers",
)

AVENGER_EXAMPLES = (
    "🔬 Research latest breakthroughs in Quantum Error Correction",
    "💻 Build a Modern Kanban Task Board with HTML, CSS & JS",
    "📑 Synthesize arXiv literature on Multimodal RAG with PDF",
)

SKILL_BADGE = {
    "research": "blue",
    "web": "green",
    "general": "purple",
}
SKILL_LABEL = {
    "research": "🔬 Deep Research",
    "web": "💻 Web Engineering",
    "general": "⚡ Autonomous Agent",
}

# Taskbar with Logo on Left Side
NEXUS_TASKBAR_HTML = """
<div class="nexus-taskbar">
  <div class="nexus-taskbar-left">
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 72" width="230" height="44">
      <defs>
        <linearGradient id="tbNexusGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#06b6d4" />
          <stop offset="35%" stop-color="#6366f1" />
          <stop offset="70%" stop-color="#a855f7" />
          <stop offset="100%" stop-color="#ec4899" />
        </linearGradient>
        <radialGradient id="tbCoreAura" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#6366f1" stop-opacity="0.8" />
          <stop offset="60%" stop-color="#06b6d4" stop-opacity="0.25" />
          <stop offset="100%" stop-color="#06b6d4" stop-opacity="0" />
        </radialGradient>
        <filter id="tbGlow">
          <feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#6366f1" flood-opacity="0.4" />
        </filter>
      </defs>
      <circle cx="36" cy="36" r="30" fill="url(#tbCoreAura)" />
      <g filter="url(#tbGlow)">
        <polygon points="36,8 60,22 60,50 36,64 12,50 12,22" fill="none" stroke="url(#tbNexusGrad)" stroke-width="2.4" stroke-linejoin="round" opacity="0.9" />
        <line x1="36" y1="8" x2="36" y2="64" stroke="url(#tbNexusGrad)" stroke-width="1.2" stroke-dasharray="2 3" opacity="0.5" />
        <line x1="12" y1="22" x2="60" y2="50" stroke="url(#tbNexusGrad)" stroke-width="1.2" stroke-dasharray="2 3" opacity="0.5" />
        <line x1="12" y1="50" x2="60" y2="22" stroke="url(#tbNexusGrad)" stroke-width="1.2" stroke-dasharray="2 3" opacity="0.5" />
        <polygon points="36,22 47,36 36,50 25,36" fill="url(#tbNexusGrad)" opacity="0.95" />
        <circle cx="36" cy="36" r="3.5" fill="#ffffff" />
        <circle cx="36" cy="8" r="3" fill="#06b6d4" />
        <circle cx="60" cy="22" r="3" fill="#6366f1" />
        <circle cx="60" cy="50" r="3" fill="#a855f7" />
        <circle cx="36" cy="64" r="3" fill="#ec4899" />
        <circle cx="12" cy="50" r="3" fill="#818cf8" />
        <circle cx="12" cy="22" r="3" fill="#38bdf8" />
      </g>
      <text x="80" y="44" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="28" font-weight="900" letter-spacing="3" fill="#ffffff">
        NEXUS
      </text>
      <rect x="226" y="21" width="70" height="28" rx="14" fill="url(#tbNexusGrad)" filter="url(#tbGlow)" />
      <text x="261" y="40" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="13" font-weight="800" letter-spacing="1" fill="#ffffff" text-anchor="middle">
        BOT
      </text>
      <text x="82" y="60" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="8.5" font-weight="700" letter-spacing="1.5" fill="#94a3b8">
        AUTONOMOUS AI GRID
      </text>
    </svg>
  </div>
  <div class="nexus-taskbar-right">
    <div class="taskbar-badge">
      <span class="pulse-dot"></span>
      <span>SYSTEM ONLINE · v2.5</span>
    </div>
  </div>
</div>
"""

# Enhanced Glossy Dark Glassmorphic Design System (Full Cover, Wide Layout)
STYLES = """<style>
/* Atmospheric Deep Cosmic Dark Background */
.stApp {
  background:
    radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.12) 0px, transparent 45%),
    radial-gradient(at 100% 0%, rgba(6, 182, 212, 0.10) 0px, transparent 45%),
    radial-gradient(at 50% 100%, rgba(168, 85, 247, 0.08) 0px, transparent 50%),
    #080b14;
  color: #f1f5f9;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
}

/* Eliminate Streamlit Default Header / Taskbar Overlap while preserving Sidebar Expand Control */
header[data-testid="stHeader"] {
  background: transparent !important;
  pointer-events: none !important;
  height: 3.5rem !important;
  z-index: 9999 !important;
}

[data-testid="stToolbar"] {
  background: transparent !important;
  pointer-events: none !important;
}

/* Hide only the unwanted right-side Streamlit taskbar buttons */
#MainMenu,
.stDeployButton,
[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"],
[data-testid="stMainMenuButton"],
[data-testid="stStatusWidget"],
[data-testid="stToolbarActions"],
[data-testid="stDecoration"],
footer {
  display: none !important;
  visibility: hidden !important;
}

/* Sidebar Expand Button (when closed) - Glowing Accessible Glass Pill */
[data-testid="stExpandSidebarButton"] {
  display: inline-flex !important;
  visibility: visible !important;
  pointer-events: auto !important;
  opacity: 1 !important;
  position: fixed !important;
  top: 1rem !important;
  left: 1rem !important;
  z-index: 100000 !important;
  background: rgba(15, 23, 42, 0.95) !important;
  backdrop-filter: blur(20px) !important;
  -webkit-backdrop-filter: blur(20px) !important;
  border: 1.5px solid rgba(99, 102, 241, 0.6) !important;
  border-radius: 12px !important;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.6), 0 0 16px rgba(99, 102, 241, 0.45) !important;
  padding: 6px 10px !important;
  cursor: pointer !important;
  transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

[data-testid="stExpandSidebarButton"]:hover {
  background: rgba(30, 41, 59, 1) !important;
  border-color: #818cf8 !important;
  box-shadow: 0 6px 24px rgba(99, 102, 241, 0.7) !important;
  transform: scale(1.08) !important;
}

[data-testid="stExpandSidebarButton"] button {
  pointer-events: auto !important;
  color: #a5b4fc !important;
  background: transparent !important;
  border: none !important;
  cursor: pointer !important;
}

[data-testid="stExpandSidebarButton"] svg {
  fill: #a5b4fc !important;
  color: #a5b4fc !important;
}

/* In-Taskbar Sidebar Toggle Button */
.taskbar-sidebar-toggle {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  background: rgba(30, 41, 59, 0.75);
  border: 1px solid rgba(255, 255, 255, 0.15);
  color: #f1f5f9;
  padding: 6px 14px;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 750;
  cursor: pointer;
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  margin-left: 14px;
}

.taskbar-sidebar-toggle:hover {
  background: rgba(99, 102, 241, 0.25);
  border-color: rgba(99, 102, 241, 0.6);
  color: #ffffff;
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.35);
}

.taskbar-sidebar-toggle svg {
  stroke: #818cf8;
}

/* Full Cover - Remove Left and Right Spaces, Clean Top Clearance */
.block-container {
  padding-top: 1.2rem !important;
  padding-bottom: 2rem !important;
  padding-left: 2rem !important;
  padding-right: 2rem !important;
  max-width: 100% !important;
  width: 100% !important;
}

/* Sidebar Glossy Dark Glassmorphism */
[data-testid="stSidebar"] {
  background: rgba(10, 14, 25, 0.90) !important;
  backdrop-filter: blur(28px) saturate(180%) !important;
  -webkit-backdrop-filter: blur(28px) saturate(180%) !important;
  border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
}

[data-testid="stSidebar"] .block-container {
  padding-top: 1rem !important;
  padding-left: 1.2rem !important;
  padding-right: 1.2rem !important;
}

/* Top Taskbar with Logo on Left Side */
.nexus-taskbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  padding: 0.65rem 1.4rem;
  margin-bottom: 1.4rem;
  border-radius: 20px;
  background: rgba(15, 23, 42, 0.75);
  backdrop-filter: blur(28px) saturate(180%);
  -webkit-backdrop-filter: blur(28px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow:
    0 10px 30px -5px rgba(0, 0, 0, 0.5),
    inset 0 1px 1px 0 rgba(255, 255, 255, 0.08);
  position: relative;
  z-index: 50;
  transition: all 0.3s ease;
}

.nexus-taskbar:hover {
  border-color: rgba(99, 102, 241, 0.35);
  box-shadow: 0 14px 36px -5px rgba(0, 0, 0, 0.65), 0 0 20px rgba(99, 102, 241, 0.15);
}

.nexus-taskbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.nexus-taskbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.taskbar-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 16px;
  border-radius: 9999px;
  background: rgba(99, 102, 241, 0.15);
  border: 1px solid rgba(99, 102, 241, 0.35);
  color: #a5b4fc;
  font-size: 0.76rem;
  font-weight: 750;
  letter-spacing: 0.08em;
  box-shadow: 0 2px 10px rgba(99, 102, 241, 0.15);
}

.pulse-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: #10b981;
  box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
  animation: pulseGlow 1.8s infinite cubic-bezier(0.66, 0, 0, 1);
  margin-right: 6px;
}

@keyframes pulseGlow {
  to { box-shadow: 0 0 0 9px rgba(16, 185, 129, 0); }
}

/* Widescreen Glass Hero Container */
.nexus-hero {
  text-align: center;
  padding: 2.6rem 2rem 2rem;
  margin-bottom: 1.6rem;
  border-radius: 26px;
  background: linear-gradient(135deg, rgba(17, 24, 39, 0.8) 0%, rgba(15, 23, 42, 0.65) 100%);
  backdrop-filter: blur(28px) saturate(180%);
  -webkit-backdrop-filter: blur(28px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow:
    0 20px 40px -10px rgba(0, 0, 0, 0.6),
    inset 0 1px 1px 0 rgba(255, 255, 255, 0.1);
  transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
}

.nexus-hero:hover {
  transform: translateY(-2px);
  border-color: rgba(99, 102, 241, 0.4);
  box-shadow:
    0 28px 50px -12px rgba(0, 0, 0, 0.75),
    0 0 24px rgba(99, 102, 241, 0.2),
    inset 0 1px 1px 0 rgba(255, 255, 255, 0.15);
}

.nexus-pill {
  display: inline-flex;
  align-items: center;
  font-size: .74rem;
  letter-spacing: .14em;
  text-transform: uppercase;
  font-weight: 800;
  color: #818cf8;
  background: rgba(99, 102, 241, 0.16);
  border: 1px solid rgba(99, 102, 241, 0.32);
  padding: .42rem 1.1rem;
  border-radius: 9999px;
  margin-bottom: .8rem;
  box-shadow: 0 4px 14px rgba(99, 102, 241, 0.15);
}

.nexus-hero h1 {
  font-size: 2.7rem;
  line-height: 1.15;
  font-weight: 850;
  letter-spacing: -.035em;
  margin: .4rem 0 .6rem;
  color: #ffffff;
}

.nexus-hero h1 span {
  background: linear-gradient(135deg, #38bdf8 0%, #818cf8 40%, #c084fc 75%, #f472b6 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.nexus-hero p {
  color: #94a3b8;
  font-size: 1.05rem;
  max-width: 760px;
  margin: 0 auto;
  line-height: 1.6;
}

/* User Profile in Sidebar */
.rag-user {
  display: flex;
  align-items: center;
  gap: .85rem;
  padding: .85rem 1rem;
  border-radius: 20px;
  background: rgba(17, 24, 39, 0.75);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  margin-bottom: 0.85rem;
  transition: all 0.25s ease;
}

.rag-user:hover {
  transform: translateY(-1px);
  border-color: rgba(99, 102, 241, 0.45);
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.55), 0 0 16px rgba(99, 102, 241, 0.15);
}

.rag-avatar {
  flex: 0 0 auto;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  color: #ffffff;
  font-size: 1.1rem;
  background: linear-gradient(135deg, #06b6d4 0%, #6366f1 50%, #8b5cf6 100%);
  box-shadow: 0 4px 14px rgba(99, 102, 241, 0.4);
}

.rag-user-name {
  font-weight: 750;
  font-size: 1.02rem;
  color: #f8fafc;
}

.rag-user-meta {
  color: #94a3b8;
  font-size: 0.78rem;
  margin-top: 1px;
}

/* Universal Glossy Dark Cards */
.rag-card, .file-card, .web-card {
  border-radius: 18px !important;
  padding: 1.05rem 1.25rem !important;
  margin-bottom: 0.9rem !important;
  background: rgba(17, 24, 39, 0.72) !important;
  backdrop-filter: blur(24px) saturate(180%) !important;
  -webkit-backdrop-filter: blur(24px) saturate(180%) !important;
  border: 1px solid rgba(255, 255, 255, 0.08) !important;
  box-shadow:
    0 10px 30px -5px rgba(0, 0, 0, 0.5),
    inset 0 1px 1px 0 rgba(255, 255, 255, 0.06) !important;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
  color: #f1f5f9 !important;
}

.rag-card:hover, .file-card:hover, .web-card:hover {
  transform: translateY(-2px) !important;
  box-shadow:
    0 18px 40px -6px rgba(0, 0, 0, 0.7),
    0 0 20px rgba(99, 102, 241, 0.2),
    inset 0 1px 1px 0 rgba(255, 255, 255, 0.12) !important;
  border-color: rgba(99, 102, 241, 0.45) !important;
}

.file-card {
  border-left: 4px solid #10b981 !important;
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.12), rgba(17, 24, 39, 0.75)) !important;
}

.web-card {
  border-left: 4px solid #6366f1 !important;
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.14), rgba(17, 24, 39, 0.75)) !important;
}

/* Chat Messages with Dark Glass Glow */
@keyframes messageEntrance {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

[data-testid="stChatMessage"] {
  animation: messageEntrance 0.3s cubic-bezier(0.16, 1, 0.3, 1);
  border-radius: 20px !important;
  margin-bottom: 0.95rem !important;
  padding: 1rem 1.25rem !important;
  background: rgba(17, 24, 39, 0.75) !important;
  backdrop-filter: blur(24px) !important;
  border: 1px solid rgba(255, 255, 255, 0.08) !important;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.45) !important;
  transition: all 0.25s ease !important;
  color: #f1f5f9 !important;
}

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.18) 0%, rgba(139, 92, 246, 0.12) 100%) !important;
  border: 1px solid rgba(99, 102, 241, 0.38) !important;
  border-radius: 20px 20px 4px 20px !important;
}

/* Interactive Dark Buttons */
.stButton > button {
  border-radius: 14px !important;
  font-weight: 650 !important;
  letter-spacing: 0.01em !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
  background: rgba(17, 24, 39, 0.85) !important;
  color: #f1f5f9 !important;
  backdrop-filter: blur(14px) !important;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35) !important;
  transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

.stButton > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.25) !important;
  border-color: rgba(99, 102, 241, 0.6) !important;
  color: #ffffff !important;
}

.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%) !important;
  color: #ffffff !important;
  border: none !important;
  box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4) !important;
}

.stButton > button[kind="primary"]:hover {
  box-shadow: 0 10px 30px rgba(99, 102, 241, 0.6) !important;
  transform: translateY(-2px) scale(1.01) !important;
}

/* Floating Glass Chat Input Bar (Dark Mode) */
.stChatInputContainer {
  background: rgba(15, 23, 42, 0.92) !important;
  backdrop-filter: blur(28px) !important;
  border: 1.5px solid rgba(99, 102, 241, 0.32) !important;
  border-radius: 22px !important;
  box-shadow: 0 12px 36px rgba(0, 0, 0, 0.6) !important;
  transition: all 0.3s ease !important;
}

.stChatInputContainer:focus-within {
  border-color: #6366f1 !important;
  box-shadow: 0 16px 42px rgba(99, 102, 241, 0.35) !important;
}

/* Metric Cards */
[data-testid="stMetric"] {
  background: rgba(17, 24, 39, 0.75) !important;
  backdrop-filter: blur(16px) !important;
  border: 1px solid rgba(255, 255, 255, 0.08) !important;
  border-radius: 16px !important;
  padding: .75rem .95rem !important;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4) !important;
  color: #f1f5f9 !important;
}

/* Pills & Chips */
.rag-chip {
  display: inline-block;
  padding: .22rem .7rem;
  border-radius: 9999px;
  font-size: .7rem;
  font-weight: 750;
  letter-spacing: .03em;
  text-transform: uppercase;
}
.rag-chip.episodic { background: rgba(59, 130, 246, 0.22); color: #60a5fa; }
.rag-chip.semantic { background: rgba(16, 185, 129, 0.22); color: #34d399; }
.rag-chip.procedural { background: rgba(245, 158, 11, 0.22); color: #fbbf24; }
.rag-chip.reflection { background: rgba(168, 85, 247, 0.22); color: #c084fc; }
.rag-chip.research { background: rgba(6, 182, 212, 0.22); color: #38bdf8; }
.rag-chip.web { background: rgba(99, 102, 241, 0.22); color: #818cf8; }

/* Glossy Dark Login Card & Auth Widgets */
.nexus-login-wrapper {
  max-width: 620px;
  margin: 0 auto 2rem auto;
}

.nexus-login-card {
  background: linear-gradient(135deg, rgba(17, 24, 39, 0.88) 0%, rgba(15, 23, 42, 0.95) 100%) !important;
  backdrop-filter: blur(28px) saturate(180%) !important;
  -webkit-backdrop-filter: blur(28px) saturate(180%) !important;
  border: 1.5px solid rgba(99, 102, 241, 0.35) !important;
  border-radius: 26px !important;
  padding: 2.2rem 2.2rem 1.8rem 2.2rem !important;
  box-shadow:
    0 24px 60px -12px rgba(0, 0, 0, 0.8),
    0 0 32px rgba(99, 102, 241, 0.18),
    inset 0 1px 1px 0 rgba(255, 255, 255, 0.12) !important;
  transition: all 0.35s ease !important;
}

.nexus-login-card:hover {
  border-color: rgba(99, 102, 241, 0.55) !important;
  box-shadow:
    0 30px 70px -12px rgba(0, 0, 0, 0.9),
    0 0 45px rgba(99, 102, 241, 0.28),
    inset 0 1px 1px 0 rgba(255, 255, 255, 0.16) !important;
}

.nexus-login-header {
  text-align: center;
  margin-bottom: 1.4rem;
}

.nexus-auth-tip {
  margin-top: 1.1rem;
  padding: 0.85rem 1.1rem;
  border-radius: 14px;
  background: rgba(99, 102, 241, 0.08);
  border: 1px solid rgba(99, 102, 241, 0.22);
  font-size: 0.82rem;
  color: #94a3b8;
  line-height: 1.6;
}

.nexus-auth-tip b {
  color: #c7d2fe;
}

.nexus-auth-tip code {
  color: #38bdf8;
  background: rgba(6, 182, 212, 0.15);
  padding: 0.15rem 0.4rem;
  border-radius: 6px;
  font-size: 0.8rem;
}
</style>"""


def inject_styles() -> None:
    st.markdown(STYLES, unsafe_allow_html=True)


def current_store() -> VectorStore:
    """One persistent collection, shared with CLI ingestion."""
    if "vector_store" not in st.session_state:
        st.session_state.vector_store = VectorStore()
    return st.session_state.vector_store


def current_memory(memory_store) -> ConversationMemory:
    cached = st.session_state.get("conversation_memory")
    if cached is None or cached.user_id != st.session_state.user_id:
        cached = ConversationMemory(st.session_state.user_id, store=memory_store)
        st.session_state.conversation_memory = cached
    return cached


def origin_badge(origin: str) -> str:
    color = SOURCE_BADGE.get(origin, "gray")
    return f":{color}-badge[{origin}]"


def render_references(references: list[dict]) -> None:
    if not references:
        return
    with st.expander(f"📚 Verified Sources & Citations ({len(references)})", expanded=False):
        for ref in references:
            modality = ref.get("modality")
            label = MODALITY_LABEL.get(modality, str(modality or "Source"))
            ref_id = ref.get("ref_id", "")
            if modality == "web":
                title = ref.get("title") or ref["source_file"]
                st.markdown(f"`[{ref_id}]` 🌐 **{label}**: [{title}]({ref['source_file']})")
                continue

            location = _reference_location(ref)
            score = ref.get("rerank_score")
            relevance = f" · relevance {score:.2f}" if isinstance(score, (int, float)) else ""
            st.markdown(
                f"`[{ref_id}]` 📄 **{label}**: **{ref['source_file']}** ({modality}){location}{relevance}"
            )


def _reference_location(ref: dict) -> str:
    page = ref.get("page")
    if page not in ("", None):
        return f" · page {page}"
    if ref.get("timestamp"):
        return f" · {ref['timestamp']}"
    return ""


def render_message(message: dict) -> None:
    if message.get("role") == "user":
        st.markdown(message.get("content", ""))
        return

    origin = message.get("origin") or message.get("source_origin") or ""
    if origin:
        st.markdown(origin_badge(origin))
    st.markdown(message.get("content", ""))
    render_references(message.get("references") or [])


def ingest_uploads(uploads, store) -> None:
    tmpdir = Path(tempfile.mkdtemp(prefix="amrag_upload_"))
    store.reset()
    progress = st.progress(0.0, text="Ingesting into vector knowledge base...")
    for index, upload in enumerate(uploads, start=1):
        path = tmpdir / upload.name
        path.write_bytes(upload.getbuffer())
        try:
            count = ingest_file(str(path), store=store)
            if count == 0:
                st.warning(
                    f"{upload.name}: no extractable text. Scanned/image-only PDFs "
                    "need OCR before they can be searched."
                )
            else:
                st.success(f"{upload.name}: stored {count} chunks")
        except Exception as exc:
            st.error(f"{upload.name}: {type(exc).__name__}: {exc}")
        progress.progress(index / len(uploads), text="Ingesting into vector knowledge base...")
    progress.empty()


def render_login_page(memory_store) -> None:
    # Top Taskbar with Logo on Left Side
    st.markdown(NEXUS_TASKBAR_HTML, unsafe_allow_html=True)

    # Centered Glossy Login Card Column
    col_left, col_center, col_right = st.columns([1, 2.2, 1])

    with col_center:
        st.markdown(
            """
            <div class="nexus-hero" style="padding: 2rem 1.6rem 1.4rem; margin-bottom: 1.2rem;">
              <div class="nexus-pill">
                <span class="pulse-dot"></span>NEXUS BOT · SECURE AUTHENTICATION GATEWAY
              </div>
              <h1 style="font-size: 2.2rem; margin: 0.2rem 0 0.4rem;">Sign In to <span>Nexus Bot</span></h1>
              <p style="font-size: 0.92rem; color: #94a3b8; max-width: 520px; margin: 0 auto; line-height: 1.5;">
                Log in to access your persistent AI workspace with Multimodal Knowledge RAG and Autonomous Deep Research agents.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            tab_login, tab_register = st.tabs(["🔑 Sign In", "✨ Create Account"])

            # -------------------------------------------------------------
            # TAB 1: SIGN IN
            # -------------------------------------------------------------
            with tab_login:
                with st.form("nexus_login_form"):
                    typed_user = st.text_input(
                        "Username or User ID",
                        value=st.session_state.get("login_user_prefill", ""),
                        placeholder="Enter your username",
                        help="Your registered Nexus Bot username",
                    )
                    typed_pwd = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your account password",
                        help="Password for your workspace",
                    )
                    remember = st.checkbox("Remember workspace session", value=True)
                    login_submitted = st.form_submit_button(
                        "🚀 Sign In to Workspace",
                        type="primary",
                        width="stretch",
                    )

                if login_submitted:
                    success, msg, user_data = verify_user(typed_user, typed_pwd)
                    if success and user_data:
                        memory_store.touch_user(user_data["username"])
                        st.session_state.authenticated = True
                        st.session_state.user_id = user_data["username"]
                        st.session_state.user_display_name = user_data["display_name"]
                        st.session_state.user_role = user_data["role"]
                        st.success(f"✅ Welcome back, {user_data['display_name']}!")
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")

            # -------------------------------------------------------------
            # TAB 2: CREATE ACCOUNT
            # -------------------------------------------------------------
            with tab_register:
                with st.form("nexus_register_form"):
                    new_uname = st.text_input(
                        "Choose Username",
                        placeholder="e.g. alex_researcher",
                        help="Minimum 3 characters, lowercase recommended",
                    )
                    new_dname = st.text_input(
                        "Full / Display Name",
                        placeholder="e.g. Dr. Alex Vance",
                        help="Shown in your workspace profile",
                    )
                    new_role = st.selectbox(
                        "Role & Department",
                        ["Lead Researcher", "AI Engineer", "Data Analyst", "Executive", "User"],
                        index=0,
                    )
                    new_pass = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Minimum 4 characters",
                    )
                    confirm_pass = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="Re-enter password to confirm",
                    )
                    reg_submitted = st.form_submit_button(
                        "✨ Create Account & Launch",
                        type="primary",
                        width="stretch",
                    )

                if reg_submitted:
                    if new_pass != confirm_pass:
                        st.error("❌ Passwords do not match. Please re-enter your password.")
                    else:
                        role_slug = new_role.lower().replace(" ", "_")
                        ok, reg_msg = create_user(
                            new_uname, new_pass, display_name=new_dname, role=role_slug
                        )
                        if ok:
                            clean_u = new_uname.strip().lower()
                            memory_store.touch_user(clean_u)
                            st.session_state.authenticated = True
                            st.session_state.user_id = clean_u
                            st.session_state.user_display_name = new_dname or clean_u.title()
                            st.session_state.user_role = role_slug
                            st.success(f"🎉 Account created! Welcome, {st.session_state.user_display_name}!")
                            st.rerun()
                        else:
                            st.error(f"❌ {reg_msg}")

        # Three Feature Highlights Cards
        st.markdown(
            """
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.8rem; margin-top: 1.4rem;">
              <div class="rag-card" style="border-left: 3px solid #06b6d4; padding: 0.8rem 1rem;">
                <span class="rag-chip research">Skill 1</span>
                <h5 style="margin: 0.3rem 0 0.1rem; color: #ffffff;">Multimodal RAG</h5>
                <p style="font-size: 0.76rem; color: #94a3b8; margin: 0;">PDF, Audio & Video with Whisper and Cross-Encoder reranking.</p>
              </div>
              <div class="rag-card" style="border-left: 3px solid #8b5cf6; padding: 0.8rem 1rem;">
                <span class="rag-chip web">Skill 2</span>
                <h5 style="margin: 0.3rem 0 0.1rem; color: #ffffff;">Agentic Avenger</h5>
                <p style="font-size: 0.76rem; color: #94a3b8; margin: 0;">10 arXiv papers with ReportLab PDF and full-stack web engineering.</p>
              </div>
              <div class="rag-card" style="border-left: 3px solid #10b981; padding: 0.8rem 1rem;">
                <span class="rag-chip semantic">Vault</span>
                <h5 style="margin: 0.3rem 0 0.1rem; color: #ffffff;">4-Tier Memory</h5>
                <p style="font-size: 0.76rem; color: #94a3b8; margin: 0;">SQLite WAL persistent episodic, semantic & procedural store.</p>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_user_card(memory: ConversationMemory) -> None:
    display = st.session_state.get("user_display_name") or memory.user_id
    role = (st.session_state.get("user_role") or "User").replace("_", " ").title()
    initials = (display[:2] or memory.user_id[:2] or "NB").upper()
    threads = len(memory.threads())

    st.markdown(
        f"""
        <div class="rag-user">
          <div class="rag-avatar">{initials}</div>
          <div style="flex: 1;">
            <div class="rag-user-name">{display}</div>
            <div class="rag-user-meta">
              <span class="pulse-dot"></span><b>{role}</b> · {threads} thread(s)
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col_u1, col_u2 = st.columns(2)
    with col_u1:
        if st.button("+ Thread", key="sidebar_new_thread_quick_btn", width="stretch", help="Create a fresh conversation thread"):
            st.session_state.thread_id = memory.create_thread()
            st.rerun()
    with col_u2:
        if st.button("🚪 Logout", key="sidebar_logout_btn", width="stretch", type="secondary", help="Sign out and return to the login screen"):
            st.session_state.authenticated = False
            st.session_state.user_id = ""
            st.session_state.user_display_name = ""
            st.session_state.user_role = ""
            st.session_state.conversation_memory = None
            st.session_state.pop("thread_id", None)
            st.rerun()


def render_thread_list(memory: ConversationMemory) -> None:
    st.markdown("#### 💬 Conversations")
    if st.button("+  New Conversation", type="primary", width="stretch"):
        st.session_state.thread_id = memory.create_thread()
        st.rerun()

    for thread in memory.threads():
        active = thread["thread_id"] == st.session_state.get("thread_id")
        title = (thread["title"] or "Untitled")[:32]
        label = f"{title} · {thread['messages']}"
        if st.button(
            label,
            key=f"thread_{thread['thread_id']}",
            width="stretch",
            type="primary" if active else "secondary",
            help=f"Thread {thread['thread_id']} · updated {thread['updated_at']}",
        ):
            st.session_state.thread_id = thread["thread_id"]
            st.rerun()


def render_knowledge_base(store: VectorStore) -> None:
    with st.expander(f"📚 Knowledge Base · {store.count()} chunks", expanded=False):
        st.caption(f"Vector Engine: `{store.engine}` (ChromaDB + SQLite fallback)")
        st.session_state.top_k = st.slider(
            "Top-K Chunks Retrieved", min_value=1, max_value=20, value=st.session_state.top_k
        )

        indexed = store.sources()
        if indexed:
            for entry in indexed:
                label = MODALITY_LABEL.get(entry["modality"], entry["modality"] or "file")
                st.markdown(f"- **{entry['source_file']}** ({label}) · {entry['chunks']} chunks")
        else:
            st.caption("No documents ingested yet.")

        st.caption("Ingestion builds your searchable vector knowledge base:")
        extensions = sorted(ext.lstrip(".") for ext in supported_extensions())
        uploads = st.file_uploader(
            "Upload PDF, image, audio, or video",
            type=extensions,
            accept_multiple_files=True,
            label_visibility="collapsed",
        )
        col_ing1, col_ing2 = st.columns(2)
        with col_ing1:
            if st.button("⚡ Ingest Files", disabled=not uploads, width="stretch", type="primary"):
                ingest_uploads(uploads, store)
                st.rerun()
        with col_ing2:
            if st.button("Reset KB", width="stretch"):
                store.reset()
                st.rerun()


def render_sidebar(memory: ConversationMemory, store: VectorStore) -> None:
    with st.sidebar:
        # Taskbar Logo inside Sidebar header
        st.markdown(
            """
            <div style="padding: 0.2rem 0 0.8rem 0;">
            """ + NEXUS_TASKBAR_HTML + """
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_user_card(memory)
        st.divider()

        # Segmented Module Switcher
        st.markdown("#### ⚡ Active Module")
        active_mod = st.session_state.get("active_module", "rag")
        col_m1, col_m2 = st.columns(2)
        if col_m1.button(
            "📚 RAG",
            type="primary" if active_mod == "rag" else "secondary",
            width="stretch",
            help="Multimodal Document Knowledge Base with Short & Long Term Memory",
        ):
            st.session_state.active_module = "rag"
            st.rerun()

        if col_m2.button(
            "🔬 Research",
            type="primary" if active_mod == "deep_research" else "secondary",
            width="stretch",
            help="Agentic Avenger: 10 arXiv Papers, Web Intelligence & Web Engineering",
        ):
            st.session_state.active_module = "deep_research"
            st.rerun()

        # Deep Research Quick Card in Sidebar
        if active_mod == "rag":
            st.markdown(
                """
                <div class="rag-card" style="border-left: 4px solid #6366f1;">
                  <span class="rag-chip web">Deep Agent</span>
                  <h4 style="margin-top: 4px; color: #ffffff;">🔬 Deep Research</h4>
                  <p style="font-size: 0.82rem; color: #94a3b8; margin-top: 2px;">
                    10 arXiv papers + live web synthesis or compile full-stack web applications.
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("🚀 Switch to Deep Research", key="sidebar_open_avenger_btn", width="stretch"):
                st.session_state.active_module = "deep_research"
                st.rerun()

            st.divider()
            render_thread_list(memory)
            st.divider()
            render_knowledge_base(store)
        else:
            st.markdown('<div class="rag-section" style="color: #ffffff;">⚡ Core Capabilities</div>', unsafe_allow_html=True)
            st.markdown(
                """
                <div class="rag-card" style="border-left: 4px solid #06b6d4;">
                  <span class="rag-chip research">Skill 1 · Deep Research</span>
                  <h4 style="margin-top: 4px; color: #ffffff;">arXiv Synthesis</h4>
                  <p style="font-size: 0.82rem; color: #94a3b8; margin-top: 2px;">10 arXiv papers + 5 Web sources with line-by-line provenance and publication PDF delivery.</p>
                </div>
                <div class="rag-card" style="border-left: 4px solid #10b981;">
                  <span class="rag-chip" style="background: rgba(16, 185, 129, 0.22); color: #34d399;">Skill 2 · Web Eng</span>
                  <h4 style="margin-top: 4px; color: #ffffff;">Full-Stack Apps</h4>
                  <p style="font-size: 0.82rem; color: #94a3b8; margin-top: 2px;">Dynamic HTML5, modern CSS, vanilla JS state engine, and backend.json persistence.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_chat(memory: ConversationMemory, store: VectorStore) -> None:
    # Taskbar anchored at top
    st.markdown(NEXUS_TASKBAR_HTML, unsafe_allow_html=True)

    thread_id = st.session_state.thread_id
    title = memory.title(thread_id)
    messages = memory.messages(thread_id, limit=60)

    # Top bar with Deep Research shortcut
    col_t1, col_t2 = st.columns([3.8, 1.2])
    with col_t1:
        st.markdown(f'<div class="rag-page-title" style="color: #ffffff; font-size: 2rem;">{title}</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="rag-page-sub" style="color: #94a3b8;">Thread <code>{thread_id}</code> · {len(messages)} message(s) · Multimodal Knowledge RAG</div>',
            unsafe_allow_html=True,
        )
    with col_t2:
        if st.button("🔬 Deep Research", key="top_deep_research_shortcut", width="stretch", help="Switch to Agentic Avenger for multi-paper arXiv research"):
            st.session_state.active_module = "deep_research"
            st.rerun()

    for message in messages:
        with st.chat_message(message["role"]):
            render_message(message)

    if not messages:
        st.caption("Suggested prompts to explore your documents:")
        columns = st.columns(len(EXAMPLES) + 1)
        for index, example in enumerate(EXAMPLES):
            if columns[index].button(example, key=f"example_{index}", width="stretch"):
                st.session_state.pending_prompt = example
                st.rerun()
        if columns[-1].button("🔬 Deep Research", key="starter_deep_res_btn", width="stretch"):
            st.session_state.active_module = "deep_research"
            st.rerun()

    prompt = st.chat_input("Message Nexus Bot (ask documents, or switch to Deep Research)...")
    if not prompt:
        prompt = st.session_state.pop("pending_prompt", None)
    if not prompt:
        return

    context = memory.context_for(thread_id, prompt)
    memory.record_user(thread_id, prompt)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving · grading · remembering..."):
            try:
                result = run_agent(
                    prompt,
                    top_k=st.session_state.top_k,
                    store=store,
                    memory_context=context["text"],
                )
                answer = result["answer"]
                origin = result.get("source_origin", "")
                references = result.get("references", [])
            except Exception as exc:
                answer = f"Something went wrong: `{type(exc).__name__}: {exc}`"
                origin = ""
                references = []
        render_message(
            {"role": "assistant", "content": answer, "origin": origin, "references": references}
        )

    memory.record_assistant(thread_id, answer, origin, references)
    memory.after_turn(thread_id, prompt, answer, origin)
    st.rerun()


def render_deep_research() -> None:
    """Renders the integrated Agentic Avenger Deep Research Interface."""
    # Taskbar anchored at top
    st.markdown(NEXUS_TASKBAR_HTML, unsafe_allow_html=True)

    col_back, col_status = st.columns([1.6, 4.4])
    with col_back:
        if st.button("← Back to Knowledge RAG", key="back_from_deep_research_btn", width="stretch"):
            st.session_state.active_module = "rag"
            st.rerun()
    with col_status:
        st.markdown(
            "<div style='text-align: right; padding-top: 7px; font-size: 0.88rem; color: #94a3b8;'>"
            "<span class='pulse-dot'></span><b>Deep Research Active</b> · Powered by Agentic Avenger</div>",
            unsafe_allow_html=True
        )

    st.markdown(
        """
        <div class="nexus-hero" style="padding-top: 1.4rem; padding-bottom: 1.6rem;">
          <div class="nexus-pill">
            <span class="pulse-dot"></span>NEXUS BOT · DEEP RESEARCH & AUTONOMOUS CODE
          </div>
          <h1>Autonomous Deep Agent.<br/><span>10 arXiv Papers · Web Intelligence · Full-Stack Apps</span></h1>
          <p>Multi-agent orchestration for rigorous scientific literature synthesis and production-grade full-stack web applications saved directly to your Desktop.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "avenger_messages" not in st.session_state:
        st.session_state.avenger_messages = [
            {
                "role": "assistant",
                "skill": "general",
                "content": (
                    "👋 **Welcome to Deep Research (Agentic Avenger).**\n\n"
                    "I am equipped with two autonomous deep capabilities:\n\n"
                    "1. 🔬 **Skill 1: Deep Research & Literature Synthesis**\n"
                    "   - Retrieves & cross-analyzes **10 peer-reviewed papers from arXiv** and **5 web sources**\n"
                    "   - Generates an exhaustive report with line-by-line provenance\n"
                    "   - Compiles a publication-grade PDF report directly to your Desktop (*when requested*)\n\n"
                    "2. 💻 **Skill 2: Full-Stack Web Application Engineering**\n"
                    "   - Generates complete web applications with semantic HTML5, modern CSS, interactive JS, and persistent `backend.json`\n"
                    "   - Includes real-time search, filters, modals, and CRUD persistence\n"
                    "   - Saves full source directly to `~/Desktop/<project_name>/` for instant launch!\n\n"
                    "What would you like to research or build?"
                ),
                "steps": [],
            }
        ]

    # Render History
    for idx, msg in enumerate(st.session_state.avenger_messages):
        with st.chat_message(msg["role"]):
            if msg["role"] == "user":
                st.markdown(msg["content"])
            else:
                skill = msg.get("skill") or "general"
                color = SKILL_BADGE.get(skill, "purple")
                label = SKILL_LABEL.get(skill, "⚡ Deep Agent")
                st.markdown(f":{color}-badge[{label}]")

                steps = msg.get("steps", [])
                if steps and len(steps) > 1:
                    with st.expander(f"🔍 Orchestrator Workflow & Sub-Agent Trace ({len(steps)} steps)", expanded=False):
                        for s in steps:
                            s_title = s.title if isinstance(s, ExecutionStep) else s.get("title", "")
                            s_details = s.details if isinstance(s, ExecutionStep) else s.get("details", "")
                            st.markdown(
                                f"""
                                <div class="rag-card" style="border-left: 3px solid #6366f1;">
                                  <h4 style="margin: 0 0 4px; color: #ffffff;">⚡ {s_title}</h4>
                                  <div style="font-size: 0.88rem; color: #94a3b8;">{s_details}</div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

                st.markdown(msg["content"])

                # Web Application Deliverable Card
                html_p = msg.get("html_path")
                if html_p and os.path.exists(html_p):
                    st.markdown(
                        f"""
                        <div class="web-card">
                          🌐 <b>Full-Stack Web App Ready on Disk</b>: <code>{html_p}</code><br/>
                          <span style="font-size: 0.82rem; color: #94a3b8;">Double-click <code>index.html</code> in Finder to launch in any browser.</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                # PDF / Text File Deliverable Card & Download
                fpath = msg.get("pdf_path") or msg.get("file_path")
                if fpath and os.path.exists(fpath):
                    fname = msg.get("pdf_filename") or os.path.basename(fpath)
                    is_pdf = fpath.endswith(".pdf")
                    mime = "application/pdf" if is_pdf else "text/plain"
                    icon = "📄" if is_pdf else "💾"

                    st.markdown(
                        f"""
                        <div class="file-card">
                          ✅ <b>Deliverable Persisted to Disk</b>: <code>{fpath}</code>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    try:
                        with open(fpath, "rb") as f:
                            file_data = f.read()
                        st.download_button(
                            label=f"{icon} Download {fname}",
                            data=file_data,
                            file_name=fname,
                            mime=mime,
                            key=f"avenger_hist_download_{idx}",
                        )
                    except Exception:
                        pass

    # Starter prompts for Deep Research
    if len(st.session_state.avenger_messages) <= 1:
        st.caption("Try one of these Deep Research prompts:")
        cols = st.columns(len(AVENGER_EXAMPLES))
        for i, example in enumerate(AVENGER_EXAMPLES):
            if cols[i].button(example, key=f"avenger_starter_{i}", width="stretch"):
                st.session_state.pending_avenger_prompt = example
                st.rerun()

    # Chat Input for Deep Research
    avenger_prompt = st.chat_input("Message Deep Research (e.g. research arXiv papers or build a web app)...")
    if not avenger_prompt:
        avenger_prompt = st.session_state.pop("pending_avenger_prompt", None)

    if avenger_prompt:
        st.session_state.avenger_messages.append({"role": "user", "content": avenger_prompt})
        with st.chat_message("user"):
            st.markdown(avenger_prompt)

        with st.chat_message("assistant"):
            live_steps = []
            with st.status("⚡ Agentic Avenger orchestrating deep workflow...", expanded=True) as status_box:
                step_container = st.container()

                def on_progress(step: ExecutionStep) -> None:
                    live_steps.append(step)
                    with step_container:
                        st.markdown(f"**⚡ {step.title}**")
                        st.caption(step.details)
                        st.divider()
                    status_box.update(label=f"⚡ {step.title}...", state="running")

                result = execute_avenger_pipeline(avenger_prompt, progress_callback=on_progress)

                if len(result.steps) <= 1:
                    status_box.update(label="⚡ Response ready", state="complete", expanded=False)
                else:
                    status_box.update(label="✅ Deep Research workflow completed successfully!", state="complete", expanded=False)

            color = SKILL_BADGE.get(result.skill, "purple")
            label = SKILL_LABEL.get(result.skill, "⚡ Deep Agent")
            st.markdown(f":{color}-badge[{label}]")
            st.markdown(result.answer)

            if result.html_path and os.path.exists(result.html_path):
                st.markdown(
                    f"""
                    <div class="web-card">
                      🌐 <b>Full-Stack Web App Ready on Disk</b>: <code>{result.html_path}</code><br/>
                      <span style="font-size: 0.82rem; color: #94a3b8;">Double-click <code>index.html</code> in Finder to launch in any browser.</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            target_file = result.pdf_path or result.file_path
            if target_file and os.path.exists(target_file):
                t_name = result.pdf_filename or os.path.basename(target_file)
                is_pdf = target_file.endswith(".pdf")
                mime = "application/pdf" if is_pdf else "text/plain"
                icon = "📄" if is_pdf else "💾"

                st.markdown(
                    f"""
                    <div class="file-card">
                      ✅ <b>Deliverable Persisted to Disk</b>: <code>{target_file}</code>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                try:
                    with open(target_file, "rb") as f:
                        file_bytes = f.read()
                    st.download_button(
                        label=f"{icon} Download {t_name}",
                        data=file_bytes,
                        file_name=t_name,
                        mime=mime,
                        key="avenger_active_download_btn",
                    )
                except Exception:
                    pass

            st.session_state.avenger_messages.append({
                "role": "assistant",
                "content": result.answer,
                "skill": result.skill,
                "steps": [
                    {"title": s.title, "details": s.details, "step_number": s.step_number}
                    for s in result.steps
                ],
                "file_path": result.file_path,
                "html_path": result.html_path,
                "web_project_dir": result.web_project_dir,
                "pdf_path": result.pdf_path,
                "pdf_filename": result.pdf_filename,
            })
            st.rerun()


def render_memory_section(memory: ConversationMemory, memory_store) -> None:
    st.divider()
    with st.expander("🧠 Memory visualization", expanded=False):
        st.markdown(
            '<div class="rag-section-sub" style="color: #94a3b8;">Short-term memory is per conversation. '
            'Long-term memory is shared across all your threads in Nexus Bot.</div>',
            unsafe_allow_html=True,
        )

        threads = memory.threads()
        active_thread = st.session_state.thread_id
        memories = memory_store.memories(memory.user_id)

        metrics = st.columns(4)
        metrics[0].metric("Conversations", len(threads))
        metrics[1].metric("Messages Here", memory_store.message_count(memory.user_id, active_thread))
        metrics[2].metric("Long-Term Memories", len(memories))
        metrics[3].metric("Routing Decisions", len(memory_store.routing_history(memory.user_id, active_thread)))

        chart_column, list_column = st.columns((1, 2))
        with chart_column:
            st.caption("Long-term memory by kind")
            counts = {kind: sum(1 for item in memories if item["kind"] == kind) for kind in MEMORY_KINDS}
            st.bar_chart(pd.DataFrame({"memories": counts}), height=200)

        with list_column:
            st.caption("Shared across all your threads")
            if not memories:
                st.caption("Nothing stored yet — ask a question and memories will appear here.")
            for kind in MEMORY_KINDS:
                items = [item for item in memories if item["kind"] == kind]
                if not items:
                    continue
                st.markdown(
                    f'<span class="rag-chip {kind}">{MEMORY_LABEL[kind]} · {len(items)}</span>',
                    unsafe_allow_html=True,
                )
                for item in items:
                    percent = int(round(float(item["importance"]) * 100))
                    st.markdown(
                        f'<div class="rag-card"><p style="color: #f1f5f9;">{item["content"]}</p>'
                        f'<div class="rag-bar"><span style="width:{percent}%"></span></div>'
                        f'<div class="rag-meta" style="color: #94a3b8;">importance {percent}% · used {item["uses"]}× · '
                        f'learned in {item["source_thread"] or "this thread"}</div></div>',
                        unsafe_allow_html=True,
                    )

        st.markdown("#### Short-term memory (summary buffer)")
        labels = {thread["thread_id"]: f"{thread['title']} ({thread['messages']} messages)" for thread in threads}
        if labels:
            picked = st.selectbox(
                "Conversation to inspect",
                list(labels),
                index=list(labels).index(active_thread) if active_thread in labels else 0,
                format_func=lambda key: labels[key],
                label_visibility="collapsed",
            )
        else:
            picked = active_thread

        short = memory.short_term.context(memory.user_id, picked)
        summary_col, buffer_col = st.columns((1, 1))
        with summary_col:
            st.caption(f"Running summary · last {memory.short_term.max_messages} messages stay verbatim")
            st.text_area(
                "summary",
                short["summary"] or "(empty — the buffer has not overflowed yet)",
                height=170,
                disabled=True,
                label_visibility="collapsed",
            )
        with buffer_col:
            st.caption(f"Buffered messages · {len(short['messages'])}")
            if not short["messages"]:
                st.caption("No messages in this buffer yet.")
            for item in short["messages"][-6:]:
                text = item["content"][:220]
                st.markdown(f"`{item['role']}` {text}")


def main() -> None:
    inject_styles()
    init_auth_db()

    if "top_k" not in st.session_state:
        st.session_state.top_k = settings.top_k

    if "active_module" not in st.session_state:
        st.session_state.active_module = "rag"

    store = current_store()
    memory_store = get_memory_store()

    # Authentication Gate: require login before accessing workspace
    if not st.session_state.get("authenticated") or not st.session_state.get("user_id"):
        render_login_page(memory_store)
        return

    memory = current_memory(memory_store)
    thread_ids = memory.thread_ids()
    if not thread_ids:
        st.session_state.thread_id = memory.create_thread()
    elif st.session_state.get("thread_id") not in thread_ids:
        st.session_state.thread_id = thread_ids[0]

    render_sidebar(memory, store)

    if st.session_state.get("active_module") == "deep_research":
        render_deep_research()
    else:
        render_chat(memory, store)
        render_memory_section(memory, memory_store)


if __name__ == "__main__":
    main()