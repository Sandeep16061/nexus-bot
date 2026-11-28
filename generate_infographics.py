"""Generate two clean, professional infographic-style architecture diagrams in 16:9 wide format.

1. Multi-Agent AI System Architecture
2. Deep Agent Architecture
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Wedge
import numpy as np

# Set modern typography & crisp rendering defaults
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Helvetica', 'Arial', 'Liberation Sans']
plt.rcParams['text.color'] = '#1E293B'
plt.rcParams['axes.edgecolor'] = '#E2E8F0'

def draw_badge(ax, x, y, text, bg_color='#EEF2FF', text_color='#4F46E5', font_size=8.5, pad=0.015):
    """Draw a small modern pill badge."""
    bbox = dict(boxstyle=f"round,pad={pad*100},rounding_size=6", fc=bg_color, ec=bg_color, lw=0)
    ax.text(x, y, text, fontsize=font_size, fontweight='bold', color=text_color, ha='center', va='center', bbox=bbox)

def draw_step_badge(ax, x, y, num, bg_color='#2563EB', text_color='#FFFFFF', radius=0.018):
    """Draw a numbered step circle badge."""
    circle = Circle((x, y), radius, facecolor=bg_color, edgecolor='#FFFFFF', linewidth=1.5, zorder=10)
    ax.add_patch(circle)
    ax.text(x, y, str(num), fontsize=10, fontweight='bold', color=text_color, ha='center', va='center', zorder=11)

def draw_card(ax, x, y, w, h, bg_color='#FFFFFF', border_color='#CBD5E1', border_width=1.5, radius=0.02, shadow=True):
    """Draw a card with subtle shadow and rounded corners."""
    if shadow:
        shadow_patch = FancyBboxPatch(
            (x + 0.003, y - 0.004), w, h,
            boxstyle=f"round,pad=0,rounding_size={radius}",
            fc='#000000', ec='none', alpha=0.06, zorder=2
        )
        ax.add_patch(shadow_patch)
    
    card_patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        fc=bg_color, ec=border_color, lw=border_width, zorder=3
    )
    ax.add_patch(card_patch)
    return card_patch


# ==============================================================================
# DIAGRAM 1: Multi-Agent AI System Architecture
# ==============================================================================
def create_multi_agent_diagram(output_path="multi_agent_system_architecture.png"):
    fig = plt.figure(figsize=(16, 9), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 0.5625) # 16:9 ratio (1.0 x 0.5625)
    ax.axis('off')

    # Background: Crisp Pure White with subtle warm tint
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')

    # Top Header & Subtitle
    ax.text(0.04, 0.525, "Multi-Agent AI System Architecture", fontsize=23, fontweight='bold', color='#0F172A', va='top')
    ax.text(0.04, 0.498, "A modular, role-based collaborative AI network designed for complex multi-step reasoning & execution", 
            fontsize=10.5, color='#64748B', va='top')
    
    # Legend at Top Right
    draw_card(ax, 0.68, 0.485, 0.28, 0.055, bg_color='#F8FAFC', border_color='#E2E8F0', border_width=1, radius=0.01, shadow=False)
    ax.text(0.69, 0.522, "ARROW FLOW LEGEND:", fontsize=8, fontweight='bold', color='#475569')
    
    # Legend Items
    ax.plot([0.69, 0.72], [0.502, 0.502], color='#2563EB', lw=2.2)
    ax.text(0.725, 0.502, "Request Flow", fontsize=8, color='#1E293B', va='center')
    
    ax.plot([0.785, 0.815], [0.502, 0.502], color='#7C3AED', lw=2.2)
    ax.text(0.82, 0.502, "Handoff / Comm", fontsize=8, color='#1E293B', va='center')
    
    ax.plot([0.89, 0.92], [0.502, 0.502], color='#059669', lw=2.2)
    ax.text(0.925, 0.502, "Data / Response", fontsize=8, color='#1E293B', va='center')

    # -------------------------------------------------------------------------
    # LEFT COLUMN: USER REQUEST (Step 1)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.04, 0.285, 0.16, 0.185, bg_color='#EFF6FF', border_color='#93C5FD', border_width=2, radius=0.016)
    draw_step_badge(ax, 0.052, 0.455, 1, bg_color='#2563EB')
    ax.text(0.12, 0.435, "[ USER ]", fontsize=15, fontweight='bold', color='#1D4ED8', ha='center')
    ax.text(0.12, 0.410, "Person / Client Input", fontsize=9.5, fontweight='bold', color='#3B82F6', ha='center')
    
    # Input modalities pills
    draw_badge(ax, 0.12, 0.365, "Web App & Chat UI", bg_color='#DBEAFE', text_color='#1E40AF', font_size=8.5)
    draw_badge(ax, 0.12, 0.335, "REST API / Webhook", bg_color='#DBEAFE', text_color='#1E40AF', font_size=8.5)
    draw_badge(ax, 0.12, 0.305, "Voice / Multimodal", bg_color='#DBEAFE', text_color='#1E40AF', font_size=8.5)
    
    ax.text(0.12, 0.265, "Step 1: User submits a complex goal\nvia interactive application or API", 
            fontsize=8, color='#64748B', ha='center', style='italic')

    # Arrow 1: User -> Orchestrator (Request)
    ax.annotate('', xy=(0.245, 0.395), xytext=(0.202, 0.395),
                arrowprops=dict(facecolor='#2563EB', edgecolor='#2563EB', width=2.5, headwidth=8, headlength=8))
    ax.text(0.223, 0.412, "Task Request", fontsize=7.5, fontweight='bold', color='#2563EB', ha='center')

    # -------------------------------------------------------------------------
    # CENTER TOP: ORCHESTRATOR / SUPERVISOR AGENT (Step 2)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.25, 0.325, 0.48, 0.145, bg_color='#1E3A8A', border_color='#1D4ED8', border_width=2, radius=0.016)
    draw_step_badge(ax, 0.265, 0.455, 2, bg_color='#60A5FA', text_color='#0F172A')
    
    ax.text(0.49, 0.435, "ORCHESTRATOR / SUPERVISOR AGENT", fontsize=14, fontweight='bold', color='#FFFFFF', ha='center')
    ax.text(0.49, 0.413, "Central Intelligent Router & Task Coordinator", fontsize=9.5, color='#93C5FD', ha='center')

    # Capabilities inside Orchestrator
    cap_x = [0.33, 0.49, 0.65]
    cap_labels = ["1. Goal Decomposition\n& Task Planning", "2. Dynamic Routing\n& Agent Selection", "3. Quality Validation\n& Final Synthesis"]
    for cx, clab in zip(cap_x, cap_labels):
        draw_card(ax, cx - 0.07, 0.34, 0.14, 0.055, bg_color='#172554', border_color='#3B82F6', border_width=1, radius=0.008, shadow=False)
        ax.text(cx, 0.367, clab, fontsize=7.8, fontweight='bold', color='#E0F2FE', ha='center', va='center')

    ax.text(0.49, 0.308, "Step 2: Analyzes intent, breaks problem into specialized sub-tasks, and coordinates agents", 
            fontsize=8, color='#475569', ha='center', style='italic')

    # Arrow 2: Downwards from Orchestrator to Specialist Agents
    ax.annotate('', xy=(0.49, 0.255), xytext=(0.49, 0.32),
                arrowprops=dict(facecolor='#2563EB', edgecolor='#2563EB', width=2.5, headwidth=8, headlength=8))
    ax.text(0.53, 0.285, "Delegates Tasks", fontsize=8, fontweight='bold', color='#2563EB', va='center')

    # -------------------------------------------------------------------------
    # CENTER MIDDLE: FOUR SPECIALIST AGENTS (Step 3 & 4)
    # -------------------------------------------------------------------------
    draw_step_badge(ax, 0.24, 0.245, 3, bg_color='#7C3AED')
    ax.text(0.26, 0.245, "Specialist Agents (Domain Experts)", fontsize=10.5, fontweight='bold', color='#4338CA', va='center')

    agents = [
        {
            "name": "Researcher Agent",
            "icon": "[Search]",
            "role": "Information Discovery",
            "tools": ["Web Search (Tavily)", "Vector RAG (Chroma)", "arXiv Paper Harvester"],
            "color": "#0284C7", "bg": "#F0F9FF", "border": "#BAE6FD"
        },
        {
            "name": "Coder Agent",
            "icon": "[Coder]",
            "role": "Software Engineering",
            "tools": ["Code Interpreter", "GitHub Integration", "Syntax Validator"],
            "color": "#16A34A", "bg": "#F0FDF4", "border": "#BBF7D0"
        },
        {
            "name": "Data Analyst Agent",
            "icon": "[Analyst]",
            "role": "Quantitative Reasoning",
            "tools": ["Python / Pandas / NumPy", "SQL Query Engine", "Matplotlib Visualizer"],
            "color": "#D97706", "bg": "#FFFBEB", "border": "#FDE68A"
        },
        {
            "name": "Writer / Reviewer",
            "icon": "[Reviewer]",
            "role": "Synthesis & Quality",
            "tools": ["Citation Verifier", "Hallucination Check", "ReportLab PDF Compiler"],
            "color": "#9333EA", "bg": "#FAF5FF", "border": "#E9D5FF"
        }
    ]

    agent_xs = [0.25, 0.38, 0.51, 0.64]
    card_w = 0.118
    for i, (ax_pos, ag) in enumerate(zip(agent_xs, agents)):
        draw_card(ax, ax_pos, 0.135, card_w, 0.095, bg_color=ag["bg"], border_color=ag["border"], border_width=1.5, radius=0.012)
        ax.text(ax_pos + card_w/2, 0.218, ag["name"], fontsize=8.2, fontweight='bold', color=ag["color"], ha='center')
        ax.text(ax_pos + card_w/2, 0.203, f"{ag['icon']} • {ag['role']}", fontsize=6.8, color='#64748B', ha='center')
        
        # Tools pills inside specialist agent
        for t_idx, tool in enumerate(ag["tools"]):
            draw_card(ax, ax_pos + 0.006, 0.178 - t_idx*0.018, card_w - 0.012, 0.015, bg_color='#FFFFFF', border_color=ag["border"], border_width=0.8, radius=0.004, shadow=False)
            ax.text(ax_pos + card_w/2, 0.185 - t_idx*0.018, tool, fontsize=6.8, color='#334155', ha='center', va='center')

    # Agent-to-Agent Communication Arrows (Step 4)
    draw_step_badge(ax, 0.24, 0.116, 4, bg_color='#7C3AED')
    ax.annotate('', xy=(0.76, 0.116), xytext=(0.26, 0.116),
                arrowprops=dict(arrowstyle='<->', color='#7C3AED', lw=2.2))
    ax.text(0.505, 0.098, "Step 4: Agent-to-Agent Communication / Peer Handoff & Quality Review", 
            fontsize=8, fontweight='bold', color='#6D28D9', ha='center')

    # -------------------------------------------------------------------------
    # BOTTOM: SHARED INFRASTRUCTURE LAYER (Step 5)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.04, 0.012, 0.72, 0.075, bg_color='#F8FAFC', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    draw_step_badge(ax, 0.052, 0.075, 5, bg_color='#475569')
    ax.text(0.075, 0.068, "SHARED INFRASTRUCTURE & RESOURCE TIER", fontsize=9.5, fontweight='bold', color='#1E293B', va='center')
    ax.text(0.075, 0.054, "Common foundational services utilized by all supervisor and specialist agents", fontsize=7.5, color='#64748B', va='center')

    shared_modules = [
        {"name": "LLM Brain Hub", "desc": "GPT-4o, Claude 3.5, Gemini 1.5, Llama 3", "bg": "#EEF2FF", "border": "#C7D2FE", "color": "#3730A3"},
        {"name": "Shared Memory Store", "desc": "Episodic, Semantic, Procedural State", "bg": "#F5F3FF", "border": "#DDD6FE", "color": "#5B21B6"},
        {"name": "Vector Database", "desc": "ChromaDB, Pinecone, FAISS Index", "bg": "#ECFDF5", "border": "#A7F3D0", "color": "#065F46"},
        {"name": "External APIs & Tools", "desc": "Search, Code Sandbox, SQL, Mail", "bg": "#FEF3C7", "border": "#FDE68A", "color": "#92400E"},
        {"name": "MCP Protocols", "desc": "Model Context Protocol Tool Connectors", "bg": "#FCE7F3", "border": "#FBCFE8", "color": "#9D174D"}
    ]

    sm_xs = [0.05, 0.195, 0.34, 0.485, 0.63]
    for sm_x, sm in zip(sm_xs, shared_modules):
        draw_card(ax, sm_x, 0.018, 0.135, 0.032, bg_color=sm["bg"], border_color=sm["border"], border_width=1, radius=0.006, shadow=False)
        ax.text(sm_x + 0.0675, 0.038, sm["name"], fontsize=7.6, fontweight='bold', color=sm["color"], ha='center')
        ax.text(sm_x + 0.0675, 0.026, sm["desc"], fontsize=6.2, color='#475569', ha='center')

    # Upward arrows connecting Shared Layer to Agents
    for ax_center in [0.309, 0.439, 0.569, 0.699]:
        ax.annotate('', xy=(ax_center, 0.132), xytext=(ax_center, 0.090),
                    arrowprops=dict(arrowstyle='->', color='#94A3B8', lw=1.5, linestyle='--'))

    # -------------------------------------------------------------------------
    # RIGHT: FINAL OUTPUT / RESPONSE (Step 6 & 7)
    # -------------------------------------------------------------------------
    # Arrow from Orchestrator to Final Answer
    ax.annotate('', xy=(0.80, 0.395), xytext=(0.735, 0.395),
                arrowprops=dict(facecolor='#059669', edgecolor='#059669', width=2.5, headwidth=8, headlength=8))
    ax.text(0.767, 0.412, "Consolidated", fontsize=7.5, fontweight='bold', color='#059669', ha='center')

    draw_card(ax, 0.805, 0.285, 0.155, 0.185, bg_color='#ECFDF5', border_color='#6EE7B7', border_width=2, radius=0.016)
    draw_step_badge(ax, 0.817, 0.455, 6, bg_color='#059669')
    ax.text(0.882, 0.435, "[ FINAL ANSWER ]", fontsize=14, fontweight='bold', color='#047857', ha='center')
    ax.text(0.882, 0.410, "Comprehensive Solution", fontsize=9.5, fontweight='bold', color='#059669', ha='center')

    draw_badge(ax, 0.882, 0.365, "Grounded Research Report", bg_color='#D1FAE5', text_color='#065F46', font_size=8)
    draw_badge(ax, 0.882, 0.335, "Executable Source Code", bg_color='#D1FAE5', text_color='#065F46', font_size=8)
    draw_badge(ax, 0.882, 0.305, "Interactive Web App / PDF", bg_color='#D1FAE5', text_color='#065F46', font_size=8)

    ax.text(0.882, 0.265, "Step 6: Orchestrator synthesizes\nverified answer back to user", 
            fontsize=8, color='#64748B', ha='center', style='italic')

    # Return loop arrow from Final Answer back to User (clean top arch)
    ax.annotate('', xy=(0.12, 0.472), xytext=(0.88, 0.472),
                arrowprops=dict(arrowstyle='->', connectionstyle="arc3,rad=-0.12", color='#059669', lw=2.2, linestyle='-.'))
    ax.text(0.50, 0.512, "Step 7: Verified Final Response & Deliverables Delivered to User", fontsize=8.5, fontweight='bold', color='#059669', ha='center')

    # -------------------------------------------------------------------------
    # RIGHT SIDE PANEL: GOVERNANCE, FRAMEWORKS & MONITORING
    # -------------------------------------------------------------------------
    draw_card(ax, 0.78, 0.012, 0.18, 0.22, bg_color='#F1F5F9', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    ax.text(0.87, 0.215, "OPERATIONAL GUARDRAILS", fontsize=9, fontweight='bold', color='#0F172A', ha='center')
    
    side_items = [
        {"title": "Agent Frameworks", "desc": "LangGraph, CrewAI, AutoGen", "color": "#4338CA"},
        {"title": "Observability & Tracing", "desc": "LangSmith, OpenTelemetry Logs", "color": "#0284C7"},
        {"title": "Safety & Guardrails", "desc": "NeMo Guardrails, PII Sanitizer", "color": "#DC2626"},
        {"title": "Human-in-the-Loop", "desc": "Human Approval on Critical Actions", "color": "#059669"}
    ]
    
    for s_idx, sitem in enumerate(side_items):
        draw_card(ax, 0.79, 0.160 - s_idx*0.046, 0.16, 0.040, bg_color='#FFFFFF', border_color='#E2E8F0', border_width=1, radius=0.006, shadow=False)
        ax.text(0.798, 0.188 - s_idx*0.046, sitem["title"], fontsize=7.6, fontweight='bold', color=sitem["color"])
        ax.text(0.798, 0.174 - s_idx*0.046, sitem["desc"], fontsize=6.5, color='#64748B')

    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#FFFFFF')
    plt.close()
    print(f"✅ Generated Multi-Agent Diagram: {output_path}")


# ==============================================================================
# DIAGRAM 2: Deep Agent Architecture
# ==============================================================================
def create_deep_agent_diagram(output_path="deep_agent_architecture.png"):
    fig = plt.figure(figsize=(16, 9), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 0.5625)
    ax.axis('off')

    # Background
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')

    # Top Header & Subtitle
    ax.text(0.04, 0.525, "Deep Agent Architecture", fontsize=23, fontweight='bold', color='#0F172A', va='top')
    ax.text(0.04, 0.498, "Autonomous long-horizon execution engine with dynamic planning, isolated sub-agents & persistent memory", 
            fontsize=10.5, color='#64748B', va='top')

    # Top Right Comparison Box ("Simple Agent" vs "Deep Agent")
    draw_card(ax, 0.61, 0.475, 0.35, 0.070, bg_color='#FEF3C7', border_color='#F59E0B', border_width=1.5, radius=0.01)
    ax.text(0.62, 0.528, "AGENT CAPABILITY COMPARISON", fontsize=8.5, fontweight='bold', color='#92400E')
    ax.text(0.62, 0.510, "• Simple Agent:", fontsize=7.8, fontweight='bold', color='#B45309')
    ax.text(0.705, 0.510, "1 loop, reactive, short context, single-step tasks", fontsize=7.8, color='#78350F')
    ax.text(0.62, 0.492, "• Deep Agent:", fontsize=7.8, fontweight='bold', color='#047857')
    ax.text(0.695, 0.492, "Multi-loop, planning tool, isolated sub-agents, files & memory for long tasks", fontsize=7.8, color='#065F46')

    # -------------------------------------------------------------------------
    # STEP 1: USER GOAL (Top Center-Left)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.04, 0.395, 0.22, 0.075, bg_color='#EFF6FF', border_color='#93C5FD', border_width=1.8, radius=0.012)
    draw_step_badge(ax, 0.052, 0.460, 1, bg_color='#2563EB')
    ax.text(0.155, 0.448, "[ USER GOAL ]", fontsize=11, fontweight='bold', color='#1D4ED8', ha='center')
    ax.text(0.155, 0.430, "Complex, Long-Horizon Mission", fontsize=8.5, fontweight='bold', color='#2563EB', ha='center')
    ax.text(0.155, 0.410, "e.g., 'Research topic, write paper, and build working web app'", 
            fontsize=7.2, color='#64748B', ha='center', style='italic')

    # Arrow from User Goal to Main Deep Agent
    ax.annotate('', xy=(0.295, 0.432), xytext=(0.265, 0.432),
                arrowprops=dict(facecolor='#2563EB', edgecolor='#2563EB', width=2.5, headwidth=8, headlength=8))
    ax.text(0.28, 0.444, "Goal", fontsize=7.5, fontweight='bold', color='#2563EB', ha='center')

    # -------------------------------------------------------------------------
    # STEP 2: MAIN DEEP AGENT (Central Hub with 4 Pillars)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.30, 0.255, 0.42, 0.215, bg_color='#0F172A', border_color='#38BDF8', border_width=2, radius=0.016)
    draw_step_badge(ax, 0.315, 0.460, 2, bg_color='#38BDF8', text_color='#0F172A')
    ax.text(0.51, 0.448, "MAIN DEEP AGENT (Supervisor Core)", fontsize=13, fontweight='bold', color='#FFFFFF', ha='center')
    ax.text(0.51, 0.430, "Maintains goal awareness, state persistence & sub-agent orchestration", fontsize=8.5, color='#94A3B8', ha='center')

    # Four Pillars Grid inside Main Deep Agent
    pillars = [
        {"name": "1. System Prompt", "desc": "Detailed mission, role,\noperating constraints & rules", "color": "#60A5FA", "border": "#1E40AF"},
        {"name": "2. Planning Tool", "desc": "Dynamic To-Do list, task breakdown,\nprogress & dependency tracking", "color": "#34D399", "border": "#065F46"},
        {"name": "3. Virtual File System", "desc": "read_file, write_file, edit_file\nfor persistent context offloading", "color": "#FBBF24", "border": "#92400E"},
        {"name": "4. LLM Brain", "desc": "Advanced reasoning engine\n(Claude 3.5, GPT-4o, Gemini 1.5)", "color": "#C084FC", "border": "#581C87"}
    ]

    pil_coords = [(0.315, 0.345), (0.515, 0.345), (0.315, 0.270), (0.515, 0.270)]
    for (px, py), pil in zip(pil_coords, pillars):
        draw_card(ax, px, py, 0.19, 0.068, bg_color='#1E293B', border_color=pil["border"], border_width=1.2, radius=0.008, shadow=False)
        ax.text(px + 0.095, py + 0.048, pil["name"], fontsize=8.5, fontweight='bold', color=pil["color"], ha='center')
        ax.text(px + 0.095, py + 0.024, pil["desc"], fontsize=6.8, color='#CBD5E1', ha='center')

    # -------------------------------------------------------------------------
    # STEP 3: THE AUTONOMOUS AGENTIC LOOP (Circular Visual)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.04, 0.135, 0.22, 0.235, bg_color='#F5F3FF', border_color='#C4B5FD', border_width=1.8, radius=0.014)
    draw_step_badge(ax, 0.052, 0.360, 6, bg_color='#7C3AED')
    ax.text(0.155, 0.348, "THE RECURSIVE LOOP", fontsize=11, fontweight='bold', color='#5B21B6', ha='center')
    ax.text(0.155, 0.332, "Continuous Re-planning & Verification", fontsize=7.5, color='#6D28D9', ha='center')

    loop_steps = [
        {"name": "PLAN", "detail": "Formulate or update to-do list", "color": "#4338CA", "bg": "#EEF2FF"},
        {"name": "ACT", "detail": "Spawn sub-agent or call tool", "color": "#0284C7", "bg": "#F0F9FF"},
        {"name": "OBSERVE", "detail": "Analyze execution output & files", "color": "#059669", "bg": "#ECFDF5"},
        {"name": "REFLECT", "detail": "Evaluate progress vs goal criteria", "color": "#D97706", "bg": "#FFFBEB"}
    ]

    for ls_idx, ls in enumerate(loop_steps):
        ly = 0.285 - ls_idx * 0.042
        draw_card(ax, 0.055, ly, 0.19, 0.035, bg_color=ls["bg"], border_color='#CBD5E1', border_width=0.8, radius=0.006, shadow=False)
        ax.text(0.065, ly + 0.022, ls["name"], fontsize=8, fontweight='bold', color=ls["color"])
        ax.text(0.065, ly + 0.010, ls["detail"], fontsize=6.8, color='#64748B')
        if ls_idx < 3:
            ax.annotate('', xy=(0.15, ly - 0.006), xytext=(0.15, ly),
                        arrowprops=dict(arrowstyle='->', color='#7C3AED', lw=1.5))
    
    # Loop back curved arrow from Reflect to Plan
    ax.annotate('', xy=(0.045, 0.29), xytext=(0.045, 0.15),
                arrowprops=dict(arrowstyle='->', connectionstyle="arc3,rad=-0.45", color='#7C3AED', lw=2))
    ax.text(0.015, 0.22, "Loop\nUntil\nDone", fontsize=7, fontweight='bold', color='#7C3AED', ha='center')

    # Arrow connecting Loop to Main Agent
    ax.annotate('', xy=(0.295, 0.32), xytext=(0.265, 0.32),
                arrowprops=dict(arrowstyle='<->', color='#7C3AED', lw=2.2))
    ax.text(0.28, 0.335, "Sync", fontsize=7.5, fontweight='bold', color='#7C3AED', ha='center')

    # -------------------------------------------------------------------------
    # STEP 4: ISOLATED SUB-AGENTS (Spawned on Demand)
    # -------------------------------------------------------------------------
    draw_step_badge(ax, 0.315, 0.225, 3, bg_color='#0284C7')
    ax.text(0.335, 0.225, "SPAWNED SUB-AGENTS (Isolated Context Windows)", fontsize=10, fontweight='bold', color='#0369A1', va='center')
    ax.text(0.335, 0.210, "Run independently in separate context; return ONLY clean final summaries to avoid prompt bloat", 
            fontsize=7.2, color='#64748B', va='center')

    sub_agents = [
        {"name": "Research Sub-Agent", "desc": "10 arXiv papers + web search.\nExtracts key findings & data.", "bg": "#F0F9FF", "border": "#38BDF8", "color": "#0284C7"},
        {"name": "Coding Sub-Agent", "desc": "Builds full-stack app files.\nRuns syntax & unit tests.", "bg": "#F0FDF4", "border": "#4ADE80", "color": "#16A34A"},
        {"name": "Critic / Review Agent", "desc": "Evaluates accuracy & logic.\nFlags hallucinated claims.", "bg": "#FAF5FF", "border": "#C084FC", "color": "#9333EA"}
    ]

    sub_xs = [0.30, 0.445, 0.59]
    for sx, sub in zip(sub_xs, sub_agents):
        draw_card(ax, sx, 0.135, 0.135, 0.068, bg_color=sub["bg"], border_color=sub["border"], border_width=1.5, radius=0.01)
        ax.text(sx + 0.0675, 0.185, sub["name"], fontsize=8.2, fontweight='bold', color=sub["color"], ha='center')
        ax.text(sx + 0.0675, 0.158, sub["desc"], fontsize=6.8, color='#334155', ha='center')

    # Arrows from Main Agent down to Sub-Agents
    for sx_center in [0.3675, 0.5125, 0.6575]:
        ax.annotate('', xy=(sx_center, 0.205), xytext=(sx_center, 0.252),
                    arrowprops=dict(facecolor='#0284C7', edgecolor='#0284C7', width=1.8, headwidth=6, headlength=6))
        ax.annotate('', xy=(sx_center + 0.015, 0.252), xytext=(sx_center + 0.015, 0.205),
                    arrowprops=dict(facecolor='#059669', edgecolor='#059669', width=1.5, headwidth=5, headlength=5))

    # -------------------------------------------------------------------------
    # STEP 5: TOOLS & MEMORY LAYERS (Bottom)
    # -------------------------------------------------------------------------
    # Tools Layer (Left)
    draw_card(ax, 0.04, 0.015, 0.33, 0.095, bg_color='#F8FAFC', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    draw_step_badge(ax, 0.052, 0.098, 4, bg_color='#D97706')
    ax.text(0.075, 0.092, "TOOLS LAYER", fontsize=9.5, fontweight='bold', color='#1E293B', va='center')
    ax.text(0.075, 0.078, "Execution primitives invoked by agents", fontsize=7.2, color='#64748B', va='center')

    tools_items = [
        ("Web Search", "Tavily / Google API"),
        ("Code Sandbox", "Bash / Python REPL"),
        ("MCP Connectors", "Standard Model Context"),
        ("File System", "read / write / edit")
    ]
    for t_idx, (t_name, t_sub) in enumerate(tools_items):
        tx = 0.052 + (t_idx % 2) * 0.155
        ty = 0.048 if t_idx < 2 else 0.022
        draw_card(ax, tx, ty, 0.145, 0.024, bg_color='#FFFBEB', border_color='#FDE68A', border_width=1, radius=0.005, shadow=False)
        ax.text(tx + 0.008, ty + 0.015, t_name, fontsize=7.2, fontweight='bold', color='#92400E')
        ax.text(tx + 0.008, ty + 0.005, t_sub, fontsize=6.2, color='#78350F')

    # Memory Layer (Right)
    draw_card(ax, 0.39, 0.015, 0.33, 0.095, bg_color='#F8FAFC', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    draw_step_badge(ax, 0.402, 0.098, 5, bg_color='#9333EA')
    ax.text(0.425, 0.092, "MEMORY & PERSISTENCE LAYER", fontsize=9.5, fontweight='bold', color='#1E293B', va='center')
    ax.text(0.425, 0.078, "Maintains continuity across long multi-hour runs", fontsize=7.2, color='#64748B', va='center')

    mem_items = [
        ("Short-term Memory", "Live conversation buffer"),
        ("Long-term Vector DB", "ChromaDB / Pinecone"),
        ("State Checkpoints", "Savepoints & rollback tags"),
        ("Virtual Files Store", "Drafts, code & JSON state")
    ]
    for m_idx, (m_name, m_sub) in enumerate(mem_items):
        mx = 0.402 + (m_idx % 2) * 0.155
        my = 0.048 if m_idx < 2 else 0.022
        draw_card(ax, mx, my, 0.145, 0.024, bg_color='#FAF5FF', border_color='#E9D5FF', border_width=1, radius=0.005, shadow=False)
        ax.text(mx + 0.008, my + 0.015, m_name, fontsize=7.2, fontweight='bold', color='#6B21A8')
        ax.text(mx + 0.008, my + 0.005, m_sub, fontsize=6.2, color='#581C87')

    # -------------------------------------------------------------------------
    # STEP 7: FINAL DELIVERABLE OUTPUT (Right Middle)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.75, 0.255, 0.21, 0.190, bg_color='#ECFDF5', border_color='#6EE7B7', border_width=2, radius=0.016)
    draw_step_badge(ax, 0.762, 0.435, 7, bg_color='#059669')
    ax.text(0.855, 0.420, "[ FINAL OUTPUT ]", fontsize=12, fontweight='bold', color='#047857', ha='center')
    ax.text(0.855, 0.400, "Verified Project Deliverables", fontsize=8.5, fontweight='bold', color='#059669', ha='center')

    outputs = [
        "• Research Report (with arXiv citations)",
        "• Full-Stack App (HTML, CSS, JS, JSON)",
        "• Analytical Charts & System Benchmarks",
        "• Verified Execution & Audit Log"
    ]
    for o_idx, out in enumerate(outputs):
        draw_card(ax, 0.76, 0.355 - o_idx*0.028, 0.19, 0.024, bg_color='#FFFFFF', border_color='#A7F3D0', border_width=1, radius=0.005, shadow=False)
        ax.text(0.768, 0.367 - o_idx*0.028, out, fontsize=7.2, color='#065F46', va='center')

    # Arrow from Main Agent to Final Output
    ax.annotate('', xy=(0.745, 0.35), xytext=(0.722, 0.35),
                arrowprops=dict(facecolor='#059669', edgecolor='#059669', width=2.5, headwidth=8, headlength=8))
    ax.text(0.733, 0.365, "Done", fontsize=7.5, fontweight='bold', color='#059669', ha='center')

    # -------------------------------------------------------------------------
    # RIGHT SIDE PANEL: GOVERNANCE & OBSERVABILITY (Bottom Right)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.75, 0.015, 0.21, 0.220, bg_color='#F1F5F9', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    ax.text(0.855, 0.218, "PLATFORM GOVERNANCE", fontsize=9, fontweight='bold', color='#0F172A', ha='center')

    gov_items = [
        ("Frameworks", "LangChain Deep Agents, LangGraph", "#4338CA"),
        ("Human-in-the-Loop", "Explicit approval before file/exec ops", "#059669"),
        ("Observability", "LangSmith multi-agent execution traces", "#0284C7"),
        ("Safety & Guardrails", "Input sanitization & code isolation", "#DC2626")
    ]
    for g_idx, (g_title, g_desc, g_col) in enumerate(gov_items):
        draw_card(ax, 0.76, 0.165 - g_idx*0.046, 0.19, 0.040, bg_color='#FFFFFF', border_color='#E2E8F0', border_width=1, radius=0.006, shadow=False)
        ax.text(0.768, 0.192 - g_idx*0.046, g_title, fontsize=7.6, fontweight='bold', color=g_col)
        ax.text(0.768, 0.178 - g_idx*0.046, g_desc, fontsize=6.5, color='#64748B')

    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#FFFFFF')
    plt.close()
    print(f"✅ Generated Deep Agent Diagram: {output_path}")


if __name__ == "__main__":
    out1 = "/Users/sandeep/Desktop/nexus bot/multi_agent_system_architecture.png"
    out2 = "/Users/sandeep/Desktop/nexus bot/deep_agent_architecture.png"
    create_multi_agent_diagram(out1)
    create_deep_agent_diagram(out2)
