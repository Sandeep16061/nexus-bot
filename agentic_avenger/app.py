"""Agentic Avenger: Autonomous Deep Agent Interface.

Two Core Skills:
1. Skill 1: Deep Research (10 arXiv Papers, 5 Web Searches, Synthesis, Conditional PDF)
2. Skill 2: Full-Stack Web Application Engineering (HTML5, Modern CSS, Vanilla JS, Backend JSON)
"""

import os
import sys
from pathlib import Path
import streamlit as st

# Setup local path & reloads
BASE_DIR = Path(__file__).resolve().parent
import importlib
import agent
import tools
import web_generator
import pdf_generator
importlib.reload(agent)
importlib.reload(tools)
importlib.reload(web_generator)
importlib.reload(pdf_generator)

from agent import (
    ExecutionStep,
    execute_avenger_pipeline,
)

# Page configuration with full wide layout (removes left/right spaces)
st.set_page_config(
    page_title="Nexus Bot | Deep Research Agent",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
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

EXAMPLES = (
    "🔬 Research latest breakthroughs in Quantum Error Correction",
    "💻 Build a Modern Kanban Task Board with HTML, CSS & JS",
    "📑 Synthesize arXiv literature on Multimodal RAG with PDF",
)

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
      <span>DEEP RESEARCH · ONLINE</span>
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
  background: rgba(17, 24, 39, 0.85);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  margin-bottom: 0.95rem;
  transition: all 0.25s ease;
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
  font-size: 1.15rem;
  background: linear-gradient(135deg, #06b6d4 0%, #6366f1 50%, #ec4899 100%);
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.4);
}

.rag-user-name {
  font-weight: 750;
  font-size: 0.92rem;
  color: #f8fafc;
  line-height: 1.25;
}

.rag-user-meta {
  font-size: 0.76rem;
  color: #94a3b8;
  display: flex;
  align-items: center;
  gap: 4px;
}

.rag-section {
  font-size: 0.74rem;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  font-weight: 800;
  color: #818cf8;
  margin: 1.1rem 0 0.6rem;
}

/* Glossy Dark Glass Cards */
.rag-card, .file-card, .web-card {
  border-radius: 20px !important;
  padding: 1.05rem 1.25rem !important;
  margin-bottom: 0.95rem !important;
  background: rgba(17, 24, 39, 0.75) !important;
  backdrop-filter: blur(24px) saturate(180%) !important;
  -webkit-backdrop-filter: blur(24px) saturate(180%) !important;
  border: 1px solid rgba(255, 255, 255, 0.09) !important;
  box-shadow:
    0 12px 30px -5px rgba(0, 0, 0, 0.5),
    inset 0 1px 1px 0 rgba(255, 255, 255, 0.08) !important;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

.rag-card:hover, .file-card:hover, .web-card:hover {
  transform: translateY(-2px) !important;
  border-color: rgba(99, 102, 241, 0.4) !important;
  box-shadow:
    0 20px 40px -8px rgba(0, 0, 0, 0.7),
    0 0 20px rgba(99, 102, 241, 0.15),
    inset 0 1px 1px 0 rgba(255, 255, 255, 0.15) !important;
}

.rag-chip {
  display: inline-block;
  padding: 0.2rem 0.65rem;
  border-radius: 9999px;
  font-size: 0.72rem;
  font-weight: 750;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  margin-bottom: 0.4rem;
}
.rag-chip.research {
  background: rgba(6, 182, 212, 0.18);
  color: #38bdf8;
  border: 1px solid rgba(6, 182, 212, 0.35);
}
.rag-chip.web {
  background: rgba(16, 185, 129, 0.18);
  color: #34d399;
  border: 1px solid rgba(16, 185, 129, 0.35);
}

.file-card { border-left: 4px solid #10b981 !important; }
.web-card { border-left: 4px solid #6366f1 !important; }

/* Glossy Dark Chat Messages */
@keyframes messageEntrance {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

[data-testid="stChatMessage"] {
  animation: messageEntrance 0.3s cubic-bezier(0.16, 1, 0.3, 1);
  border-radius: 22px !important;
  margin-bottom: 1.1rem !important;
  padding: 1.1rem 1.35rem !important;
  background: rgba(15, 23, 42, 0.75) !important;
  backdrop-filter: blur(28px) saturate(180%) !important;
  -webkit-backdrop-filter: blur(28px) saturate(180%) !important;
  border: 1px solid rgba(255, 255, 255, 0.09) !important;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4) !important;
  color: #f1f5f9 !important;
  transition: all 0.25s ease !important;
}

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
  background: linear-gradient(135deg, rgba(30, 41, 59, 0.85) 0%, rgba(15, 23, 42, 0.9) 100%) !important;
  border: 1px solid rgba(99, 102, 241, 0.3) !important;
  box-shadow: 0 12px 32px rgba(99, 102, 241, 0.12) !important;
}

/* Glossy Buttons */
.stButton > button {
  border-radius: 16px !important;
  font-weight: 700 !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
  background: rgba(30, 41, 59, 0.7) !important;
  color: #f1f5f9 !important;
  backdrop-filter: blur(16px) !important;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.3) !important;
  transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

.stButton > button:hover {
  transform: translateY(-2px) !important;
  background: rgba(51, 65, 85, 0.8) !important;
  border-color: rgba(99, 102, 241, 0.5) !important;
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.25) !important;
}

.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #9333ea 100%) !important;
  color: #ffffff !important;
  border: 1px solid rgba(255, 255, 255, 0.2) !important;
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.4) !important;
}

.stButton > button[kind="primary"]:hover {
  box-shadow: 0 12px 32px rgba(99, 102, 241, 0.6) !important;
  transform: translateY(-2px) scale(1.01) !important;
}

/* Glossy Dark Chat Input */
.stChatInputContainer {
  background: rgba(15, 23, 42, 0.85) !important;
  backdrop-filter: blur(28px) saturate(180%) !important;
  -webkit-backdrop-filter: blur(28px) saturate(180%) !important;
  border: 1.5px solid rgba(255, 255, 255, 0.14) !important;
  border-radius: 24px !important;
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.5) !important;
  transition: all 0.3s ease !important;
}

.stChatInputContainer:focus-within {
  border-color: #818cf8 !important;
  box-shadow: 0 18px 46px rgba(99, 102, 241, 0.3) !important;
}
</style>"""

def inject_styles() -> None:
    st.markdown(STYLES, unsafe_allow_html=True)


inject_styles()


def main() -> None:
    pass


# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "skill": "general",
            "content": (
                "👋 **Greetings! I am Agentic Avenger.**\n\n"
                "I am an autonomous **Deep Agent** equipped with two primary core skills:\n\n"
                "1. 🔬 **Skill 1: Deep Research & Literature Synthesis**\n"
                "   - Analyzes **10 peer-reviewed papers from arXiv** and **5 live web intelligence sources**\n"
                "   - Synthesizes an exhaustive, citation-backed technical report\n"
                "   - Compiles a publication-grade PDF report directly to your Desktop (*when requested*)\n\n"
                "2. 💻 **Skill 2: Full-Stack Web Application Engineering**\n"
                "   - Generates complete web applications with HTML5, modern CSS, interactive JS, and persistent `backend.json`\n"
                "   - Includes CRUD operations, real-time search, filters, modals, and export capabilities\n"
                "   - Saves full source directly to `~/Desktop/<project_name>/` for instant launch!\n\n"
                "What would you like to research or build today?"
            ),
            "steps": [],
        }
    ]

# Sidebar matching MultiAgent_RAG layout
with st.sidebar:
    st.markdown(
        """
        <div style="text-align: center; padding: 0.6rem 0 1rem;">
          <div style="display: inline-flex; align-items: center; justify-content: center; width: 48px; height: 48px; border-radius: 16px; background: linear-gradient(135deg, #06b6d4 0%, #6366f1 50%, #ec4899 100%); box-shadow: 0 4px 18px rgba(99, 102, 241, 0.45); font-size: 1.5rem; margin-bottom: 0.5rem;">⚡</div>
          <div style="font-weight: 900; font-size: 1.15rem; letter-spacing: 0.12em; color: #ffffff;">NEXUS BOT</div>
          <div style="font-size: 0.72rem; color: #818cf8; letter-spacing: 0.1em; font-weight: 750;">AUTONOMOUS RESEARCH GRID</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="rag-user">
          <div class="rag-avatar">⚡</div>
          <div style="flex: 1;">
            <div class="rag-user-name">Nexus Bot</div>
            <div class="rag-user-meta"><span class="pulse-dot"></span>Deep Research Active</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("+  New session", type="primary", width="stretch"):
        st.session_state.messages = [
            {
                "role": "assistant",
                "skill": "general",
                "content": "👋 **Session refreshed.** What would you like to research or build?",
                "steps": [],
            }
        ]
        st.rerun()

    st.divider()

    st.markdown('<div class="rag-section">⚡ Core Skills</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="rag-card" style="border-left: 4px solid #06b6d4;">
          <span class="rag-chip research">Skill 1 · Deep Research</span>
          <h4 style="margin-top: 4px; color: #ffffff;">Scientific Synthesis</h4>
          <p style="font-size: 0.8rem; color: #94a3b8; margin-top: 2px;">10 arXiv papers + 5 Web sources with line-by-line provenance and publication PDF delivery.</p>
        </div>
        <div class="rag-card" style="border-left: 4px solid #10b981;">
          <span class="rag-chip web">Skill 2 · Web Engineering</span>
          <h4 style="margin-top: 4px; color: #ffffff;">Full-Stack Apps</h4>
          <p style="font-size: 0.8rem; color: #94a3b8; margin-top: 2px;">Dynamic HTML5, modern CSS themes, vanilla JS state engine, and backend.json persistence.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    # Session Activity Metrics
    st.markdown('<div class="rag-section">📊 Session Metrics</div>', unsafe_allow_html=True)
    user_turns = sum(1 for m in st.session_state.messages if m.get("role") == "user")
    web_apps_count = sum(1 for m in st.session_state.messages if m.get("html_path"))
    deliverables_count = sum(1 for m in st.session_state.messages if m.get("pdf_path") or m.get("file_path"))

    metrics = st.columns(3)
    metrics[0].metric("Turns", user_turns)
    metrics[1].metric("Apps", web_apps_count)
    metrics[2].metric("Files", deliverables_count)

# Top Taskbar with Logo on Left Side
st.markdown(NEXUS_TASKBAR_HTML, unsafe_allow_html=True)

# Hero Banner with Logo & Peaceful Colors
st.markdown(
    """
    <div class="nexus-hero">
      <div class="nexus-pill">
        <span class="pulse-dot"></span>NEXUS BOT · AUTONOMOUS DEEP RESEARCH GRID
      </div>
      <h1>Autonomous Deep Agent.<br/><span>Research deeply. Build full-stack apps.</span></h1>
      <p>Multi-agent orchestration for rigorous scientific literature synthesis and production-grade full-stack web applications saved directly to your Desktop.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Render Chat History
for idx, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            # Skill badge
            skill = msg.get("skill") or "general"
            color = SKILL_BADGE.get(skill, "purple")
            label = SKILL_LABEL.get(skill, "⚡ Deep Agent")
            st.markdown(f":{color}-badge[{label}]")

            # Orchestrator & sub-agent execution trace expander
            steps = msg.get("steps", [])
            if steps and len(steps) > 1:
                with st.expander(f"🔍 Orchestrator Workflow & Sub-Agent Trace ({len(steps)} steps)", expanded=False):
                    for s in steps:
                        s_title = s.title if isinstance(s, ExecutionStep) else s.get("title", "")
                        s_details = s.details if isinstance(s, ExecutionStep) else s.get("details", "")
                        st.markdown(
                            f"""
                            <div class="rag-card">
                              <h4>⚡ {s_title}</h4>
                              <div style="font-size: 0.88rem; opacity: 0.85;">{s_details}</div>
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
                      🌐 <b>Web Application Ready on Disk</b>: <code>{html_p}</code><br/>
                      <span class="rag-meta">Double-click <code>index.html</code> in Finder to launch in any browser.</span>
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
                        key=f"hist_download_{idx}",
                    )
                except Exception:
                    pass

# Example Starter Pills (if only intro message exists)
if len(st.session_state.messages) <= 1:
    st.caption("Not sure where to start? Try one of these prompts:")
    cols = st.columns(len(EXAMPLES))
    for i, example in enumerate(EXAMPLES):
        if cols[i].button(example, key=f"starter_example_{i}", width="stretch"):
            st.session_state.pending_prompt = example
            st.rerun()

# Chat Input
user_prompt = st.chat_input("Message Agentic Avenger (e.g. research arXiv or create a web app with html/css/js)...")
if not user_prompt:
    user_prompt = st.session_state.pop("pending_prompt", None)

if user_prompt:
    # 1. Append User Message
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)

    # 2. Execute Deep Agent Pipeline
    with st.chat_message("assistant"):
        live_steps: list[ExecutionStep] = []

        with st.status("⚡ Agentic Avenger orchestrating workflow...", expanded=True) as status_box:
            step_container = st.container()

            def on_progress(step: ExecutionStep) -> None:
                live_steps.append(step)
                with step_container:
                    st.markdown(f"**⚡ {step.title}**")
                    st.caption(step.details)
                    st.divider()
                status_box.update(label=f"⚡ {step.title}...", state="running")

            result = execute_avenger_pipeline(user_prompt, progress_callback=on_progress)

            if len(result.steps) <= 1:
                status_box.update(label="⚡ Response ready", state="complete", expanded=False)
            else:
                status_box.update(label="✅ Agentic Avenger workflow completed successfully!", state="complete", expanded=False)

        # Skill badge
        color = SKILL_BADGE.get(result.skill, "purple")
        label = SKILL_LABEL.get(result.skill, "⚡ Deep Agent")
        st.markdown(f":{color}-badge[{label}]")

        st.markdown(result.answer)

        # Web Application Deliverable Card
        if result.html_path and os.path.exists(result.html_path):
            st.markdown(
                f"""
                <div class="web-card">
                  🌐 <b>Web Application Ready on Disk</b>: <code>{result.html_path}</code><br/>
                  <span class="rag-meta">Double-click <code>index.html</code> in Finder to launch in any browser.</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # File Deliverable Card & Download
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
                    key="active_chat_download_btn",
                )
            except Exception:
                pass

        # Save to session history
        st.session_state.messages.append({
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
