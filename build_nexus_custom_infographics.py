"""Generate two clean, professional 16:9 infographic architecture diagrams completely tailored to the NEXUS BOT / NEXUS BOX project.

Diagram 1: Multi-Agent AI System Architecture (Nexus Bot Multimodal Knowledge RAG)
Diagram 2: Deep Agent Architecture (Agentic Avenger Deep Research & Web Engineering Engine)
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Circle

# Configure clean typography & styling
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Helvetica', 'Arial', 'Liberation Sans']
plt.rcParams['text.color'] = '#1E293B'
plt.rcParams['axes.edgecolor'] = '#E2E8F0'

def draw_card(ax, x, y, w, h, bg_color='#FFFFFF', border_color='#CBD5E1', border_width=1.5, radius=0.016, shadow=True):
    """Draw a rounded container card with subtle shadow."""
    if shadow:
        shadow_patch = FancyBboxPatch(
            (x + 0.003, y - 0.004), w, h,
            boxstyle=f"round,pad=0,rounding_size={radius}",
            fc='#000000', ec='none', alpha=0.045, zorder=2
        )
        ax.add_patch(shadow_patch)
    
    card_patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        fc=bg_color, ec=border_color, lw=border_width, zorder=3
    )
    ax.add_patch(card_patch)
    return card_patch

def draw_step_badge(ax, x, y, num, bg_color='#2563EB', text_color='#FFFFFF', radius=0.014):
    """Draw a numbered step badge circle."""
    circle = Circle((x, y), radius, facecolor=bg_color, edgecolor='#FFFFFF', linewidth=1.5, zorder=10)
    ax.add_patch(circle)
    ax.text(x, y, str(num), fontsize=9.5, fontweight='bold', color=text_color, ha='center', va='center', zorder=11)

def draw_badge(ax, x, y, text, bg_color='#EEF2FF', text_color='#4F46E5', font_size=7.2, pad=0.012):
    """Draw a small modern pill badge."""
    bbox = dict(boxstyle=f"round,pad={pad*100},rounding_size=4", fc=bg_color, ec=bg_color, lw=0)
    ax.text(x, y, text, fontsize=font_size, fontweight='bold', color=text_color, ha='center', va='center', bbox=bbox, zorder=8)


# ==============================================================================
# DIAGRAM 1: Multi-Agent AI System Architecture (Nexus Bot Multimodal RAG)
# ==============================================================================
def create_nexus_multiagent_diagram(output_path="multi_agent_system_architecture.png"):
    fig = plt.figure(figsize=(16, 9), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 0.5625) # 16:9 ratio
    ax.axis('off')

    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')

    # Header & Project Subtitle
    ax.text(0.04, 0.536, "Multi-Agent AI System Architecture", fontsize=22, fontweight='bold', color='#0F172A', va='top')
    ax.text(0.04, 0.510, "Nexus Bot · Autonomous Multimodal Knowledge RAG with LangGraph StateGraph, Cross-Encoder Reranking, & Tiered Memory", 
            fontsize=9.8, color='#64748B', va='top')

    # Flow Legend (Top Right)
    draw_card(ax, 0.70, 0.495, 0.26, 0.048, bg_color='#F8FAFC', border_color='#E2E8F0', border_width=1, radius=0.008, shadow=False)
    ax.text(0.71, 0.528, "DATA FLOW LEGEND:", fontsize=7.2, fontweight='bold', color='#475569')
    ax.plot([0.71, 0.735], [0.510, 0.510], color='#2563EB', lw=2.2)
    ax.text(0.74, 0.510, "User Request", fontsize=7.2, color='#1E293B', va='center')
    ax.plot([0.795, 0.820], [0.510, 0.510], color='#7C3AED', lw=2.2)
    ax.text(0.825, 0.510, "State Transition", fontsize=7.2, color='#1E293B', va='center')
    ax.plot([0.89, 0.915], [0.510, 0.510], color='#059669', lw=2.2)
    ax.text(0.92, 0.510, "Final Answer", fontsize=7.2, color='#1E293B', va='center')

    # -------------------------------------------------------------------------
    # STEP 1: USER INPUT & MULTIMODAL INGESTION (Left Column)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.04, 0.278, 0.165, 0.198, bg_color='#EFF6FF', border_color='#93C5FD', border_width=2, radius=0.014)
    draw_step_badge(ax, 0.052, 0.460, 1, bg_color='#2563EB')
    ax.text(0.122, 0.442, "[ USER / CLIENT ]", fontsize=11.5, fontweight='bold', color='#1D4ED8', ha='center')
    ax.text(0.122, 0.422, "Nexus Bot Streamlit UI (Port 8501)", fontsize=7.8, color='#3B82F6', ha='center')

    draw_badge(ax, 0.122, 0.380, "PDF Ingest (PyMuPDF / fitz)", bg_color='#DBEAFE', text_color='#1E40AF', font_size=7.2)
    draw_badge(ax, 0.122, 0.350, "Audio/Video (Groq Whisper)", bg_color='#DBEAFE', text_color='#1E40AF', font_size=7.2)
    draw_badge(ax, 0.122, 0.320, "Natural Language Text Query", bg_color='#DBEAFE', text_color='#1E40AF', font_size=7.2)

    ax.text(0.122, 0.292, "Step 1: User uploads files or asks\nquestions via edge-to-edge dark UI", 
            fontsize=7.2, color='#64748B', ha='center', style='italic')

    # Arrow 1: User -> Orchestrator
    ax.annotate('', xy=(0.238, 0.385), xytext=(0.207, 0.385),
                arrowprops=dict(facecolor='#2563EB', edgecolor='#2563EB', width=2.2, headwidth=6.5, headlength=6.5))
    ax.text(0.222, 0.398, "Query", fontsize=7.2, fontweight='bold', color='#2563EB', ha='center')

    # -------------------------------------------------------------------------
    # STEP 2: LANGGRAPH SUPERVISOR & REASONING PIPELINE (Center Large Box)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.240, 0.278, 0.520, 0.198, bg_color='#0F172A', border_color='#38BDF8', border_width=2, radius=0.016)
    draw_step_badge(ax, 0.252, 0.460, 2, bg_color='#38BDF8', text_color='#0F172A')
    
    ax.text(0.500, 0.448, "LANGGRAPH MULTI-AGENT STATEGRAPH", fontsize=12.5, fontweight='bold', color='#FFFFFF', ha='center')
    ax.text(0.500, 0.428, "Autonomous Directed Graph with Deterministic Evaluation & Fallback Routing", fontsize=8, color='#93C5FD', ha='center')

    # 5 Sequential Graph Nodes inside Supervisor Box
    graph_nodes = [
        {"name": "1. retrieve", "desc": "ChromaDB Store\ntop_k=8 chunks", "color": "#38BDF8"},
        {"name": "2. rerank", "desc": "Cross-Encoder\nms-marco-MiniLM", "color": "#818CF8"},
        {"name": "3. grade", "desc": "Score Evaluation\nHigh: 0.70 | Low: 0.01", "color": "#FBBF24"},
        {"name": "4. judge", "desc": "Groq gpt-oss-120b\nSufficiency Verdict", "color": "#F472B6"},
        {"name": "5. web_search", "desc": "Tavily Search API\n5 Live Web Sources", "color": "#34D399"}
    ]

    node_xs = [0.255, 0.355, 0.455, 0.555, 0.655]
    for n_idx, (nx, node) in enumerate(zip(node_xs, graph_nodes)):
        draw_card(ax, nx, 0.320, 0.090, 0.088, bg_color='#1E293B', border_color=node["color"], border_width=1.2, radius=0.008, shadow=False)
        ax.text(nx + 0.045, 0.386, node["name"], fontsize=7.6, fontweight='bold', color=node["color"], ha='center')
        ax.text(nx + 0.045, 0.348, node["desc"], fontsize=6.3, color='#CBD5E1', ha='center')
        if n_idx < 4:
            ax.annotate('', xy=(nx + 0.098, 0.364), xytext=(nx + 0.090, 0.364),
                        arrowprops=dict(arrowstyle='->', color='#94A3B8', lw=1.5))

    ax.text(0.500, 0.292, "Step 2: LangGraph StateGraph executes retrieve -> rerank -> grade -> judge -> web_search (fallback)", 
            fontsize=7.4, color='#94A3B8', ha='center', style='italic')

    # Arrow down to Generation & Memory Nodes
    ax.annotate('', xy=(0.500, 0.245), xytext=(0.500, 0.276),
                arrowprops=dict(facecolor='#7C3AED', edgecolor='#7C3AED', width=2.0, headwidth=6, headlength=6))
    ax.text(0.540, 0.260, "Sufficiency Verdict", fontsize=7.2, fontweight='bold', color='#7C3AED', va='center')

    # -------------------------------------------------------------------------
    # STEP 3: DUAL GENERATION & SYNTHESIS AGENTS (Center Middle)
    # -------------------------------------------------------------------------
    draw_step_badge(ax, 0.230, 0.242, 3, bg_color='#7C3AED')
    ax.text(0.248, 0.242, "Specialist Synthesis & Audit Agents", fontsize=9.8, fontweight='bold', color='#4338CA', va='center')

    agents = [
        {
            "name": "generate_kb Node",
            "tag": "[KB SPECIALIST]",
            "desc": "Synthesizes strict KB answer\nusing high-confidence local\ndocument chunks",
            "badge": "Badge: Knowledge Base",
            "color": "#0284C7", "bg": "#F0F9FF", "border": "#BAE6FD"
        },
        {
            "name": "generate_web Node",
            "tag": "[HYBRID SPECIALIST]",
            "desc": "Blends local ChromaDB with\nlive Tavily search when doc\nchunks are insufficient",
            "badge": "Badge: Internet / Both",
            "color": "#D97706", "bg": "#FFFBEB", "border": "#FDE68A"
        },
        {
            "name": "Sufficiency Judge",
            "tag": "[QUALITY JUDGE]",
            "desc": "Evaluates completeness\nwith Groq gpt-oss-120b\nto prevent hallucinations",
            "badge": "Metric: binary_score",
            "color": "#9333EA", "bg": "#FAF5FF", "border": "#E9D5FF"
        },
        {
            "name": "Self-Reflection Agent",
            "tag": "[AUDIT & METRICS]",
            "desc": "Computes chunk relevance,\nturn confidence & logs\nreflection to memory.db",
            "badge": "Store: memory.db",
            "color": "#16A34A", "bg": "#F0FDF4", "border": "#BBF7D0"
        }
    ]

    agent_xs = [0.240, 0.375, 0.510, 0.645]
    card_w = 0.115
    for i, (ax_pos, ag) in enumerate(zip(agent_xs, agents)):
        draw_card(ax, ax_pos, 0.134, card_w, 0.096, bg_color=ag["bg"], border_color=ag["border"], border_width=1.5, radius=0.010)
        ax.text(ax_pos + card_w/2, 0.214, ag["name"], fontsize=8.0, fontweight='bold', color=ag["color"], ha='center')
        ax.text(ax_pos + card_w/2, 0.200, ag["tag"], fontsize=6.6, fontweight='bold', color='#64748B', ha='center')
        ax.text(ax_pos + card_w/2, 0.170, ag["desc"], fontsize=6.2, color='#334155', ha='center', linespacing=1.2)
        draw_card(ax, ax_pos + 0.006, 0.139, card_w - 0.012, 0.016, bg_color='#FFFFFF', border_color=ag["border"], border_width=0.8, radius=0.004, shadow=False)
        ax.text(ax_pos + card_w/2, 0.147, ag["badge"], fontsize=6.2, fontweight='bold', color=ag["color"], ha='center', va='center')

    # Agent Communication / State Handoff (Step 4)
    draw_step_badge(ax, 0.230, 0.116, 4, bg_color='#7C3AED')
    ax.annotate('', xy=(0.760, 0.116), xytext=(0.245, 0.116),
                arrowprops=dict(arrowstyle='<->', color='#7C3AED', lw=1.8))
    ax.text(0.500, 0.104, "Step 4: Dynamic State Handoff across LangGraph nodes via AgentState TypedDict", 
            fontsize=7.4, fontweight='bold', color='#6D28D9', ha='center')

    # -------------------------------------------------------------------------
    # STEP 5: SHARED BACKEND STORAGE & 4-TIER MEMORY (Bottom)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.04, 0.015, 0.720, 0.076, bg_color='#F8FAFC', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    draw_step_badge(ax, 0.052, 0.076, 5, bg_color='#475569')
    ax.text(0.074, 0.070, "NEXUS BOT PERSISTENCE & 4-TIER MEMORY LAYER", fontsize=9.0, fontweight='bold', color='#1E293B', va='center')
    ax.text(0.074, 0.056, "Persistent local SQLite WAL databases + ChromaDB vector embeddings", fontsize=7.0, color='#64748B', va='center')

    storage_nodes = [
        {"name": "Episodic Memory", "path": "memory.db", "desc": "Chat threads & turns", "bg": "#EEF2FF", "border": "#C7D2FE", "color": "#3730A3"},
        {"name": "Semantic Memory", "path": "memory.db", "desc": "Facts, entities & profile", "bg": "#F5F3FF", "border": "#DDD6FE", "color": "#5B21B6"},
        {"name": "Procedural Memory", "path": "memory.db", "desc": "Learned tool preferences", "bg": "#ECFDF5", "border": "#A7F3D0", "color": "#065F46"},
        {"name": "ChromaDB Store", "path": "chroma_store/", "desc": "all-MiniLM-L6 embeddings", "bg": "#FEF3C7", "border": "#FDE68A", "color": "#92400E"},
        {"name": "SQLite Fallback", "path": "fallback.db", "desc": "Zero-dependency vector DB", "bg": "#FCE7F3", "border": "#FBCFE8", "color": "#9D174D"}
    ]

    st_xs = [0.050, 0.193, 0.336, 0.479, 0.622]
    for sx, sn in zip(st_xs, storage_nodes):
        draw_card(ax, sx, 0.020, 0.133, 0.030, bg_color=sn["bg"], border_color=sn["border"], border_width=1, radius=0.006, shadow=False)
        ax.text(sx + 0.0665, 0.038, sn["name"], fontsize=7.2, fontweight='bold', color=sn["color"], ha='center')
        ax.text(sx + 0.0665, 0.026, sn["desc"], fontsize=6.0, color='#475569', ha='center')

    # Connection lines from Storage to Graph
    for ax_c in [0.297, 0.432, 0.567, 0.702]:
        ax.annotate('', xy=(ax_c, 0.132), xytext=(ax_c, 0.093),
                    arrowprops=dict(arrowstyle='->', color='#94A3B8', lw=1.2, linestyle='--'))

    # -------------------------------------------------------------------------
    # STEP 6: SIDE PANEL - TECH STACK & MONITORING (Bottom Right)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.785, 0.015, 0.175, 0.245, bg_color='#F1F5F9', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    draw_step_badge(ax, 0.796, 0.245, 6, bg_color='#475569')
    ax.text(0.875, 0.242, "TECH STACK & MONITORING", fontsize=8.2, fontweight='bold', color='#0F172A', ha='center')

    stack_items = [
        ("LLM Brain", "Groq gpt-oss-120b", "#4338CA"),
        ("Embeddings", "all-MiniLM-L6-v2", "#0284C7"),
        ("Reranker", "ms-marco-MiniLM", "#D97706"),
        ("Speech Ingest", "Groq whisper-large-v3", "#059669"),
        ("Orchestrator", "LangGraph StateGraph", "#9333EA"),
        ("Observability", "SQLite Turn Inspector", "#475569")
    ]
    for s_idx, (stitle, sdesc, scol) in enumerate(stack_items):
        draw_card(ax, 0.793, 0.198 - s_idx*0.034, 0.158, 0.029, bg_color='#FFFFFF', border_color='#E2E8F0', border_width=1, radius=0.005, shadow=False)
        ax.text(0.801, 0.217 - s_idx*0.034, stitle, fontsize=6.8, fontweight='bold', color=scol)
        ax.text(0.801, 0.205 - s_idx*0.034, sdesc, fontsize=5.8, color='#64748B')

    # -------------------------------------------------------------------------
    # STEP 7: FINAL RESPONSE (Right Box)
    # -------------------------------------------------------------------------
    # Arrow from LangGraph/Supervisor directly to Final Response
    ax.annotate('', xy=(0.783, 0.377), xytext=(0.760, 0.377),
                arrowprops=dict(facecolor='#059669', edgecolor='#059669', width=2.0, headwidth=6, headlength=6))
    ax.text(0.771, 0.396, "Output", fontsize=7.0, fontweight='bold', color='#059669', ha='center')

    draw_card(ax, 0.785, 0.278, 0.175, 0.198, bg_color='#ECFDF5', border_color='#6EE7B7', border_width=2, radius=0.014)
    draw_step_badge(ax, 0.796, 0.460, 7, bg_color='#059669')
    ax.text(0.875, 0.442, "[ FINAL RESPONSE ]", fontsize=11.5, fontweight='bold', color='#047857', ha='center')
    ax.text(0.875, 0.422, "Grounded with Provenance", fontsize=7.8, color='#059669', ha='center')

    draw_badge(ax, 0.875, 0.380, "Line-by-Line Citations", bg_color='#D1FAE5', text_color='#065F46', font_size=7.2)
    draw_badge(ax, 0.875, 0.350, "Source Badges (KB / Web)", bg_color='#D1FAE5', text_color='#065F46', font_size=7.2)
    draw_badge(ax, 0.875, 0.320, "Confidence Grade Score", bg_color='#D1FAE5', text_color='#065F46', font_size=7.2)

    ax.text(0.875, 0.292, "Step 7: Verified answer delivered\nto Streamlit chat UI with memory inspect", 
            fontsize=7.0, color='#64748B', ha='center', style='italic')

    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#FFFFFF')
    plt.close()
    print(f"✅ Generated Nexus Multi-Agent Diagram: {output_path}")


# ==============================================================================
# DIAGRAM 2: Deep Agent Architecture (Agentic Avenger Deep Research)
# ==============================================================================
def create_nexus_deep_agent_diagram(output_path="deep_agent_architecture.png"):
    fig = plt.figure(figsize=(16, 9), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 0.5625)
    ax.axis('off')

    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')

    # Header & Subtitle
    ax.text(0.04, 0.536, "Deep Agent Architecture", fontsize=22, fontweight='bold', color='#0F172A', va='top')
    ax.text(0.04, 0.510, "Agentic Avenger · Autonomous Deep Research & Full-Stack Web Engineering Engine with 40s Cognitive Pacing", 
            fontsize=9.8, color='#64748B', va='top')

    # Top Right Comparison Box ("Simple RAG Agent" vs "Nexus Deep Agent")
    draw_card(ax, 0.59, 0.478, 0.37, 0.068, bg_color='#FEF3C7', border_color='#F59E0B', border_width=1.5, radius=0.01)
    ax.text(0.60, 0.530, "ARCHITECTURE COMPARISON IN THIS PROJECT", fontsize=8.0, fontweight='bold', color='#92400E')
    ax.text(0.60, 0.512, "• Simple RAG Agent:", fontsize=7.4, fontweight='bold', color='#B45309')
    ax.text(0.695, 0.512, "Single pass, top-8 chunks, short question-answering", fontsize=7.4, color='#78350F')
    ax.text(0.60, 0.494, "• Nexus Deep Agent:", fontsize=7.4, fontweight='bold', color='#047857')
    ax.text(0.692, 0.494, "10 arXiv papers + 5 web sources + ReportLab PDF + web app", fontsize=7.4, color='#065F46')

    # -------------------------------------------------------------------------
    # STEP 1: USER MISSION GOAL (Top Left)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.04, 0.370, 0.20, 0.088, bg_color='#EFF6FF', border_color='#93C5FD', border_width=1.8, radius=0.012)
    draw_step_badge(ax, 0.052, 0.444, 1, bg_color='#2563EB')
    ax.text(0.145, 0.435, "[ USER MISSION GOAL ]", fontsize=10.5, fontweight='bold', color='#1D4ED8', ha='center')
    ax.text(0.145, 0.416, "Skill 1 (Research) or Skill 2 (Web)", fontsize=8.0, fontweight='bold', color='#2563EB', ha='center')
    ax.text(0.145, 0.388, "e.g., 'Research Quantum Computing with PDF'\nor 'Build Full Kanban Web App'", 
            fontsize=6.8, color='#64748B', ha='center', style='italic')

    # Arrow from User Goal to Main Agent
    ax.annotate('', xy=(0.272, 0.414), xytext=(0.242, 0.414),
                arrowprops=dict(facecolor='#2563EB', edgecolor='#2563EB', width=2.0, headwidth=6.5, headlength=6.5))
    ax.text(0.257, 0.426, "Mission", fontsize=7.2, fontweight='bold', color='#2563EB', ha='center')

    # -------------------------------------------------------------------------
    # STEP 2: MAIN DEEP AGENT (Agentic Avenger Core - 4 Pillars)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.275, 0.250, 0.440, 0.210, bg_color='#0F172A', border_color='#38BDF8', border_width=2, radius=0.016)
    draw_step_badge(ax, 0.288, 0.446, 2, bg_color='#38BDF8', text_color='#0F172A')
    ax.text(0.495, 0.438, "AGENTIC AVENGER CORE (Deep Agent)", fontsize=12.5, fontweight='bold', color='#FFFFFF', ha='center')
    ax.text(0.495, 0.420, "40-Second Cognitive Pacing Engine with Multi-Stage Verification", fontsize=8.0, color='#93C5FD', ha='center')

    pillars = [
        {"name": "1. AVENGER_SYSTEM_PROMPT", "desc": "Mandates line citations, academic\ntone & zero XML tag leakage", "color": "#60A5FA", "border": "#1E40AF"},
        {"name": "2. plan_tool_execution", "desc": "Intent classifier & dynamic To-Do list\ntracking multi-step sub-agent tasks", "color": "#34D399", "border": "#065F46"},
        {"name": "3. Virtual File Operations", "desc": "Scaffolds Desktop folders, index.html,\nstyle.css, app.js & backend.json", "color": "#FBBF24", "border": "#92400E"},
        {"name": "4. Groq LLM Endpoint", "desc": "openai/gpt-oss-120b high-throughput\nreasoning engine via OpenAI SDK", "color": "#C084FC", "border": "#581C87"}
    ]

    pil_coords = [(0.290, 0.336), (0.500, 0.336), (0.290, 0.264), (0.500, 0.264)]
    for (px, py), pil in zip(pil_coords, pillars):
        draw_card(ax, px, py, 0.200, 0.065, bg_color='#1E293B', border_color=pil["border"], border_width=1.2, radius=0.008, shadow=False)
        ax.text(px + 0.100, py + 0.046, pil["name"], fontsize=7.5, fontweight='bold', color=pil["color"], ha='center')
        ax.text(px + 0.100, py + 0.022, pil["desc"], fontsize=6.3, color='#CBD5E1', ha='center')

    # -------------------------------------------------------------------------
    # STEP 6: THE AUTONOMOUS AGENTIC LOOP (Left Card)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.04, 0.125, 0.20, 0.225, bg_color='#F5F3FF', border_color='#C4B5FD', border_width=1.8, radius=0.014)
    draw_step_badge(ax, 0.052, 0.336, 6, bg_color='#7C3AED')
    ax.text(0.145, 0.328, "THE RECURSIVE LOOP", fontsize=10.5, fontweight='bold', color='#5B21B6', ha='center')
    ax.text(0.145, 0.312, "40s Minimum Cognitive Pacing", fontsize=7.2, color='#6D28D9', ha='center')

    loop_steps = [
        {"name": "1. PLAN", "detail": "Classify skill & build execution steps", "color": "#4338CA", "bg": "#EEF2FF"},
        {"name": "2. ACT", "detail": "Harvest 10 arXiv papers or build web app", "color": "#0284C7", "bg": "#F0F9FF"},
        {"name": "3. OBSERVE", "detail": "Verify citations & inspect files on disk", "color": "#059669", "bg": "#ECFDF5"},
        {"name": "4. REFLECT", "detail": "Sanitize output & compile PDF report", "color": "#D97706", "bg": "#FFFBEB"}
    ]

    for ls_idx, ls in enumerate(loop_steps):
        ly = 0.268 - ls_idx * 0.040
        draw_card(ax, 0.052, ly, 0.176, 0.033, bg_color=ls["bg"], border_color='#CBD5E1', border_width=0.8, radius=0.006, shadow=False)
        ax.text(0.060, ly + 0.020, ls["name"], fontsize=7.4, fontweight='bold', color=ls["color"])
        ax.text(0.060, ly + 0.008, ls["detail"], fontsize=6.2, color='#64748B')
        if ls_idx < 3:
            ax.annotate('', xy=(0.145, ly - 0.005), xytext=(0.145, ly),
                        arrowprops=dict(arrowstyle='->', color='#7C3AED', lw=1.3))
    
    # Loop back curved arrow on left
    ax.annotate('', xy=(0.046, 0.27), xytext=(0.046, 0.14),
                arrowprops=dict(arrowstyle='->', connectionstyle="arc3,rad=-0.35", color='#7C3AED', lw=1.8))
    ax.text(0.022, 0.205, "Loop\nUntil\nDone", fontsize=6.5, fontweight='bold', color='#7C3AED', ha='center')

    # Arrow connecting Loop to Main Agent
    ax.annotate('', xy=(0.272, 0.315), xytext=(0.242, 0.315),
                arrowprops=dict(arrowstyle='<->', color='#7C3AED', lw=2.0))
    ax.text(0.257, 0.328, "Sync", fontsize=7.2, fontweight='bold', color='#7C3AED', ha='center')

    # -------------------------------------------------------------------------
    # STEP 3: ISOLATED SUB-AGENTS (Spawned by Avenger in Dedicated Container)
    # -------------------------------------------------------------------------
    # Two Central Communication Bus Arrows connecting Main Agent to Sub-Agents
    ax.annotate('', xy=(0.470, 0.232), xytext=(0.470, 0.250),
                arrowprops=dict(facecolor='#0284C7', edgecolor='#0284C7', width=1.8, headwidth=5, headlength=5))
    ax.annotate('', xy=(0.520, 0.250), xytext=(0.520, 0.232),
                arrowprops=dict(facecolor='#059669', edgecolor='#059669', width=1.8, headwidth=5, headlength=5))
    ax.text(0.440, 0.241, "Task Delegation ↓", fontsize=6.5, fontweight='bold', color='#0284C7', ha='right', va='center')
    ax.text(0.550, 0.241, "Clean Result ↑", fontsize=6.5, fontweight='bold', color='#059669', ha='left', va='center')

    # Sub-Agents Outer Container
    draw_card(ax, 0.275, 0.116, 0.440, 0.114, bg_color='#F0F9FF', border_color='#BAE6FD', border_width=1.5, radius=0.012)
    draw_step_badge(ax, 0.288, 0.218, 3, bg_color='#0284C7')
    ax.text(0.306, 0.218, "SPAWNED SPECIALIST SUB-AGENTS (Isolated Context Windows)", fontsize=8.6, fontweight='bold', color='#0369A1', va='center')
    ax.text(0.704, 0.218, "Distilled Handoff", fontsize=6.8, fontweight='bold', color='#0284C7', ha='right', va='center')

    sub_agents = [
        {
            "name": "arXiv Literature Agent",
            "desc": "search_research_papers()\nFetches 10 peer-reviewed papers\nwith abstracts, IDs & links",
            "bg": "#FFFFFF", "border": "#38BDF8", "color": "#0284C7"
        },
        {
            "name": "Full-Stack Web Agent",
            "desc": "generate_web_application()\nCreates HTML5, CSS themes,\napp.js state & backend.json",
            "bg": "#FFFFFF", "border": "#4ADE80", "color": "#16A34A"
        },
        {
            "name": "Literature Synthesizer",
            "desc": "RESEARCH_SYNTHESIS PROMPT\n5-section academic report with\ninline [[Ref X: arXiv ID]]",
            "bg": "#FFFFFF", "border": "#C084FC", "color": "#9333EA"
        }
    ]

    sub_xs = [0.285, 0.428, 0.571]
    card_sw = 0.134
    for sx, sub in zip(sub_xs, sub_agents):
        draw_card(ax, sx, 0.123, card_sw, 0.076, bg_color=sub["bg"], border_color=sub["border"], border_width=1.2, radius=0.008, shadow=False)
        ax.text(sx + card_sw/2, 0.183, sub["name"], fontsize=7.6, fontweight='bold', color=sub["color"], ha='center')
        ax.text(sx + card_sw/2, 0.150, sub["desc"], fontsize=6.1, color='#334155', ha='center', linespacing=1.18)

    # -------------------------------------------------------------------------
    # STEP 4 & 5: TOOLS & COMPILATION TIER (Bottom)
    # -------------------------------------------------------------------------
    # Tools Layer (Step 4)
    draw_card(ax, 0.04, 0.015, 0.335, 0.095, bg_color='#F8FAFC', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    draw_step_badge(ax, 0.052, 0.098, 4, bg_color='#D97706')
    ax.text(0.075, 0.092, "CORE RESEARCH & EXECUTION TOOLS", fontsize=8.8, fontweight='bold', color='#1E293B', va='center')
    ax.text(0.075, 0.078, "Native Python tool functions in tools.py & web_generator.py", fontsize=6.8, color='#64748B', va='center')

    tools_items = [
        ("search_research_papers", "arXiv API query (10 papers)"),
        ("search_web", "Tavily API (5 web results)"),
        ("sanitize_llm_text", "Strips leaked XML & think tags"),
        ("Desktop Scaffolder", "Creates ~/Desktop/ folders directly")
    ]
    for t_idx, (t_name, t_sub) in enumerate(tools_items):
        tx = 0.052 + (t_idx % 2) * 0.155
        ty = 0.048 if t_idx < 2 else 0.022
        draw_card(ax, tx, ty, 0.145, 0.024, bg_color='#FFFBEB', border_color='#FDE68A', border_width=1, radius=0.005, shadow=False)
        ax.text(tx + 0.008, ty + 0.015, t_name, fontsize=6.8, fontweight='bold', color='#92400E')
        ax.text(tx + 0.008, ty + 0.005, t_sub, fontsize=5.8, color='#78350F')

    # ReportLab & Packaging Engine (Step 5)
    draw_card(ax, 0.390, 0.015, 0.335, 0.095, bg_color='#F8FAFC', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    draw_step_badge(ax, 0.402, 0.098, 5, bg_color='#9333EA')
    ax.text(0.425, 0.092, "DELIVERABLE COMPILATION ENGINES", fontsize=8.8, fontweight='bold', color='#1E293B', va='center')
    ax.text(0.425, 0.078, "pdf_generator.py & web_generator.py subsystems", fontsize=6.8, color='#64748B', va='center')

    compile_items = [
        ("ReportLab PDF Engine", "build_pdf_document() to Desktop"),
        ("Full-Stack Web Engine", "HTML5 + theme CSS + vanilla JS"),
        ("JSON State Database", "backend.json dynamic persistence"),
        ("Execution Tracer", "ExecutionStep data class logging")
    ]
    for c_idx, (c_name, c_sub) in enumerate(compile_items):
        cx = 0.402 + (c_idx % 2) * 0.155
        cy = 0.048 if c_idx < 2 else 0.022
        draw_card(ax, cx, cy, 0.145, 0.024, bg_color='#FAF5FF', border_color='#E9D5FF', border_width=1, radius=0.005, shadow=False)
        ax.text(cx + 0.008, cy + 0.015, c_name, fontsize=6.8, fontweight='bold', color='#6B21A8')
        ax.text(cx + 0.008, cy + 0.005, c_sub, fontsize=5.8, color='#581C87')

    # -------------------------------------------------------------------------
    # STEP 7: FINAL TANGIBLE OUTPUTS (Right Box)
    # -------------------------------------------------------------------------
    draw_card(ax, 0.745, 0.250, 0.215, 0.210, bg_color='#ECFDF5', border_color='#6EE7B7', border_width=2, radius=0.016)
    draw_step_badge(ax, 0.757, 0.446, 7, bg_color='#059669')
    ax.text(0.852, 0.435, "[ DELIVERABLES ON DISK ]", fontsize=11.0, fontweight='bold', color='#047857', ha='center')
    ax.text(0.852, 0.418, "Directly Saved to ~/Desktop/", fontsize=7.8, color='#059669', ha='center')

    outputs = [
        "• Publication PDF (ReportLab + arXiv citations)",
        "• Web App Folder (index.html, style.css, app.js)",
        "• Persistent Database (backend.json CRUD store)",
        "• Step-by-Step Execution Trace in UI"
    ]
    for o_idx, out in enumerate(outputs):
        draw_card(ax, 0.755, 0.365 - o_idx*0.030, 0.195, 0.026, bg_color='#FFFFFF', border_color='#A7F3D0', border_width=1, radius=0.005, shadow=False)
        ax.text(0.762, 0.378 - o_idx*0.030, out, fontsize=6.6, color='#065F46', va='center')

    # Arrow from Main Agent to Final Output
    ax.annotate('', xy=(0.742, 0.355), xytext=(0.718, 0.355),
                arrowprops=dict(facecolor='#059669', edgecolor='#059669', width=2.2, headwidth=6.5, headlength=6.5))
    ax.text(0.730, 0.368, "Done", fontsize=7.2, fontweight='bold', color='#059669', ha='center')

    # -------------------------------------------------------------------------
    # RIGHT SIDE PANEL: PROJECT FRAMEWORK & GOVERNANCE
    # -------------------------------------------------------------------------
    draw_card(ax, 0.745, 0.015, 0.215, 0.215, bg_color='#F1F5F9', border_color='#CBD5E1', border_width=1.5, radius=0.012)
    ax.text(0.852, 0.214, "PLATFORM & SYSTEM DESIGN", fontsize=8.6, fontweight='bold', color='#0F172A', ha='center')

    gov_items = [
        ("Cognitive Pacing", "Enforced >= 40s multi-stage validation", "#4338CA"),
        ("Citation Mandate", "Strict [[Ref X: arXiv]] inline provenance", "#0284C7"),
        ("XML Tag Sanitizer", "Regex purge of pseudo-tool & think tags", "#DC2626"),
        ("Desktop Scaffolding", "Direct OS file writing with path checks", "#059669")
    ]
    for g_idx, (g_title, g_desc, g_col) in enumerate(gov_items):
        draw_card(ax, 0.755, 0.162 - g_idx*0.044, 0.195, 0.038, bg_color='#FFFFFF', border_color='#E2E8F0', border_width=1, radius=0.006, shadow=False)
        ax.text(0.763, 0.188 - g_idx*0.044, g_title, fontsize=7.2, fontweight='bold', color=g_col)
        ax.text(0.763, 0.174 - g_idx*0.044, g_desc, fontsize=6.0, color='#64748B')

    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#FFFFFF')
    plt.close()
    print(f"✅ Generated Nexus Deep Agent Diagram: {output_path}")


if __name__ == "__main__":
    out1 = "/Users/sandeep/Desktop/nexus bot/multi_agent_system_architecture.png"
    out2 = "/Users/sandeep/Desktop/nexus bot/deep_agent_architecture.png"
    create_nexus_multiagent_diagram(out1)
    create_nexus_deep_agent_diagram(out2)
