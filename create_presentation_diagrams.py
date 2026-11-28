"""Generate high-resolution visual diagrams for the Nexus Box presentation."""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path

OUTPUT_DIR = Path("presentation_assets")
OUTPUT_DIR.mkdir(exist_ok=True)

# Common styling
plt.rcParams['font.sans-serif'] = 'Helvetica, Arial, DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'


def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=300)
    fig.patch.set_facecolor('#0d1117')
    ax.set_facecolor('#0d1117')
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    # Title
    ax.text(7, 7.1, "NEXUS BOX: 5-TIER AUTONOMOUS ARCHITECTURE", 
            ha='center', va='center', color='#ffffff', fontsize=18, fontweight='bold')
    ax.text(7, 6.7, "Unified Multimodal Ingestion • Dual-Tier Memory • LangGraph CRAG • Autonomous Delivery", 
            ha='center', va='center', color='#8b949e', fontsize=11)

    # 5 Columns / Tiers
    tiers = [
        {"name": "Tier 1: Ingestion", "color": "#38bdf8", "sub": "Multimodal Parser", "x": 0.5,
         "items": ["PDF Parser (PyMuPDF)", "Image OCR (Tesseract)", "Audio Speech-to-Text", "Video Audio Extract"]},
        {"name": "Tier 2: Knowledge Bank", "color": "#818cf8", "sub": "Vector & Graph Store", "x": 3.2,
         "items": ["MiniLM-L6-v2 Embeddings", "ChromaDB Vector Store", "SQLite Fallback Store", "Rich Metadata Schema"]},
        {"name": "Tier 3: Memory Engine", "color": "#c084fc", "sub": "Dual-Layer Recall", "x": 5.9,
         "items": ["Short-Term Summary Buffer", "Long-Term Fact Store", "Heuristic Memory Router", "Episodic & Semantic Cards"]},
        {"name": "Tier 4: Agent Core", "color": "#f472b6", "sub": "LangGraph & CRAG", "x": 8.6,
         "items": ["Cross-Encoder Reranker", "LLM Sufficiency Judge", "Tavily Web Fallback", "Cognitive Pacing (>=40s)"]},
        {"name": "Tier 5: Deliverables", "color": "#34d399", "sub": "Autonomous Output", "x": 11.3,
         "items": ["Grounded Citations", "Publication PDF Report", "Full-Stack Web Apps", "Local Desktop Delivery"]}
    ]

    for t in tiers:
        # Card background
        rect = patches.FancyBboxPatch((t["x"], 0.8), 2.2, 5.5, boxstyle="round,pad=0.15,rounding_size=0.25",
                                     linewidth=1.8, edgecolor=t["color"], facecolor='#161b22')
        ax.add_patch(rect)

        # Header box
        header_rect = patches.FancyBboxPatch((t["x"] + 0.1, 5.3), 2.0, 0.8, boxstyle="round,pad=0.1,rounding_size=0.15",
                                            facecolor=t["color"], edgecolor='none')
        ax.add_patch(header_rect)
        ax.text(t["x"] + 1.1, 5.75, t["name"], ha='center', va='center', color='#0d1117', fontsize=10.5, fontweight='bold')
        ax.text(t["x"] + 1.1, 5.45, t["sub"], ha='center', va='center', color='#1e293b', fontsize=8.5, fontweight='bold')

        # Items
        for idx, item in enumerate(t["items"]):
            y_pos = 4.4 - (idx * 0.95)
            item_box = patches.FancyBboxPatch((t["x"] + 0.15, y_pos - 0.28), 1.9, 0.65, boxstyle="round,pad=0.08,rounding_size=0.12",
                                             facecolor='#21262d', edgecolor='#30363d', linewidth=1)
            ax.add_patch(item_box)
            ax.text(t["x"] + 1.1, y_pos + 0.05, item, ha='center', va='center', color='#e6edf3', fontsize=8.8, fontweight='500')

    # Flow arrows between columns
    for i in range(4):
        x_start = tiers[i]["x"] + 2.25
        x_end = tiers[i+1]["x"] - 0.05
        ax.annotate("", xy=(x_end, 3.5), xytext=(x_start, 3.5),
                    arrowprops=dict(arrowstyle="->", color="#58a6ff", lw=2.5, mutation_scale=15))

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "architecture_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created architecture_diagram.png")


def create_workflow_diagram():
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=300)
    fig.patch.set_facecolor('#0d1117')
    ax.set_facecolor('#0d1117')
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    # Title
    ax.text(7, 7.1, "NEXUS BOX: CORRECTIVE RAG (CRAG) WORKFLOW", 
            ha='center', va='center', color='#ffffff', fontsize=18, fontweight='bold')
    ax.text(7, 6.7, "Dynamic Decision Engine: Retrieve -> Cross-Encoder Rerank -> Sufficiency Gate -> Fallback -> Grounded Answer", 
            ha='center', va='center', color='#8b949e', fontsize=11)

    # Nodes definition
    nodes = [
        {"id": "q", "x": 0.8, "y": 4.5, "w": 1.8, "h": 1.2, "title": "User Query", "sub": "Chat or Deep Research", "color": "#6366f1"},
        {"id": "ret", "x": 3.2, "y": 4.5, "w": 2.0, "h": 1.2, "title": "ChromaDB Retrieval", "sub": "Top-K Chunks + Metadata", "color": "#38bdf8"},
        {"id": "rr", "x": 5.8, "y": 4.5, "w": 2.0, "h": 1.2, "title": "Cross-Encoder", "sub": "Sigmoid Score (0..1)", "color": "#818cf8"},
        {"id": "gate", "x": 8.4, "y": 4.5, "w": 2.2, "h": 1.2, "title": "Sufficiency Gate", "sub": "Score ≥ 0.7 vs ≤ 0.01", "color": "#f59e0b"},
        {"id": "kb_gen", "x": 11.2, "y": 5.6, "w": 2.3, "h": 1.2, "title": "Generate from KB", "sub": "Origin: Knowledge Base", "color": "#10b981"},
        {"id": "web", "x": 11.2, "y": 3.4, "w": 2.3, "h": 1.2, "title": "Tavily Web Search", "sub": "Origin: Internet / Both", "color": "#ec4899"},
        {"id": "judge", "x": 8.4, "y": 1.8, "w": 2.2, "h": 1.2, "title": "LLM Judge", "sub": "Borderline Evaluation", "color": "#a855f7"},
        {"id": "out", "x": 6.0, "y": 0.4, "w": 3.0, "h": 0.9, "title": "Verified Grounded Answer + Citations", "sub": "Traceable Page & Timestamp Badges", "color": "#34d399"}
    ]

    for n in nodes:
        rect = patches.FancyBboxPatch((n["x"], n["y"]), n["w"], n["h"], boxstyle="round,pad=0.1,rounding_size=0.18",
                                     linewidth=1.8, edgecolor=n["color"], facecolor='#161b22')
        ax.add_patch(rect)
        ax.text(n["x"] + n["w"]/2, n["y"] + n["h"]*0.65, n["title"], ha='center', va='center', color='#ffffff', fontsize=10, fontweight='bold')
        ax.text(n["x"] + n["w"]/2, n["y"] + n["h"]*0.3, n["sub"], ha='center', va='center', color=n["color"], fontsize=8.5, fontweight='600')

    # Arrows
    def draw_arrow(x1, y1, x2, y2, label="", color="#58a6ff"):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color=color, lw=2, mutation_scale=14))
        if label:
            mx, my = (x1 + x2)/2, (y1 + y2)/2 + 0.18
            ax.text(mx, my, label, ha='center', va='center', color='#f0f6fc', fontsize=8.2, fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.2", facecolor='#0d1117', edgecolor='#30363d', lw=0.8))

    draw_arrow(2.6, 5.1, 3.2, 5.1)
    draw_arrow(5.2, 5.1, 5.8, 5.1)
    draw_arrow(7.8, 5.1, 8.4, 5.1)

    draw_arrow(10.6, 5.4, 11.2, 6.0, label="Score ≥ 0.7 (High)", color="#10b981")
    draw_arrow(10.6, 4.8, 11.2, 4.2, label="Score ≤ 0.01 (Low)", color="#ec4899")
    draw_arrow(9.5, 4.5, 9.5, 3.0, label="Borderline", color="#a855f7")

    draw_arrow(9.5, 1.8, 6.0 + 1.5, 1.3, label="Sufficient", color="#10b981")
    draw_arrow(10.6, 2.4, 11.2, 3.4, label="Insufficient", color="#ec4899")

    draw_arrow(12.35, 5.6, 9.0, 0.85, color="#10b981")
    draw_arrow(12.35, 3.4, 8.5, 0.85, color="#ec4899")

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "workflow_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created workflow_diagram.png")


def create_deep_research_workflow():
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=300)
    fig.patch.set_facecolor('#0d1117')
    ax.set_facecolor('#0d1117')
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    # Title
    ax.text(7, 7.1, "AGENTIC AVENGER: DEEP RESEARCH & CODE ENGINE", 
            ha='center', va='center', color='#ffffff', fontsize=18, fontweight='bold')
    ax.text(7, 6.7, "Dual Core Autonomous Skills with Deliberate Cognitive Pacing (≥40 Seconds)", 
            ha='center', va='center', color='#8b949e', fontsize=11)

    # 4 Sequential Stages
    stages = [
        {"x": 0.6, "y": 1.5, "w": 2.8, "h": 4.6, "color": "#38bdf8", "num": "STAGE 1", "title": "Autonomous Planning",
         "items": ["• Query Decomposition", "• Skill Route: Research / Web", "• Tool Invocation Blueprint", "• Zero-Leakage Prompt Prep"]},
        {"x": 3.8, "y": 1.5, "w": 2.8, "h": 4.6, "color": "#818cf8", "num": "STAGE 2", "title": "Multi-Source Harvester",
         "items": ["• 10 arXiv Papers (cs.AI, LG)", "• Extract Formulas & Abstracts", "• 5 Live Web Sources (Tavily)", "• Empirical Benchmarks Sync"]},
        {"x": 7.0, "y": 1.5, "w": 2.8, "h": 4.6, "color": "#c084fc", "num": "STAGE 3", "title": "Paced Synthesis Engine",
         "items": ["• Cognitive Pacing (≥40s)", "• Line-by-Line Citations", "• Anti-Hallucination Guard", "• Regex XML Clean-up"]},
        {"x": 10.2, "y": 1.5, "w": 3.2, "h": 4.6, "color": "#34d399", "num": "STAGE 4", "title": "Artifact Delivery",
         "items": ["• Publication PDF (ReportLab)", "• Full-Stack App (HTML/CSS/JS)", "• Dynamic backend.json Seed", "• Direct ~/Desktop Persistence"]}
    ]

    for s in stages:
        rect = patches.FancyBboxPatch((s["x"], s["y"]), s["w"], s["h"], boxstyle="round,pad=0.15,rounding_size=0.2",
                                     linewidth=2, edgecolor=s["color"], facecolor='#161b22')
        ax.add_patch(rect)

        # Stage header
        badge = patches.FancyBboxPatch((s["x"] + 0.15, s["y"] + s["h"] - 0.7), s["w"] - 0.3, 0.55,
                                      boxstyle="round,pad=0.08,rounding_size=0.12", facecolor=s["color"], edgecolor='none')
        ax.add_patch(badge)
        ax.text(s["x"] + s["w"]/2, s["y"] + s["h"] - 0.35, s["num"], ha='center', va='center', color='#0d1117', fontsize=9.5, fontweight='bold')
        ax.text(s["x"] + s["w"]/2, s["y"] + s["h"] - 0.55, s["title"], ha='center', va='center', color='#0d1117', fontsize=8.2, fontweight='bold')

        # Items
        for idx, item in enumerate(s["items"]):
            y_item = s["y"] + s["h"] - 1.4 - (idx * 0.75)
            ax.text(s["x"] + 0.25, y_item, item, ha='left', va='center', color='#e6edf3', fontsize=9.2, fontweight='500')

    # Connecting arrows
    for i in range(3):
        x1 = stages[i]["x"] + stages[i]["w"] + 0.05
        x2 = stages[i+1]["x"] - 0.05
        ax.annotate("", xy=(x2, 3.8), xytext=(x1, 3.8),
                    arrowprops=dict(arrowstyle="->", color="#58a6ff", lw=2.5, mutation_scale=15))

    # Bottom badge
    bot_box = patches.FancyBboxPatch((2.5, 0.4), 9.0, 0.75, boxstyle="round,pad=0.1,rounding_size=0.15",
                                    facecolor='#21262d', edgecolor='#6366f1', lw=1.5)
    ax.add_patch(bot_box)
    ax.text(7.0, 0.78, "KEY RESULT: Zero Hallucinations, Provenance Ledger & Instant Click-to-Run Local Artifacts",
            ha='center', va='center', color='#38bdf8', fontsize=10.5, fontweight='bold')

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "deep_research_workflow.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created deep_research_workflow.png")


def create_requirements_matrix():
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=300)
    fig.patch.set_facecolor('#0d1117')
    ax.set_facecolor('#0d1117')
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    # Title
    ax.text(7, 7.1, "NEXUS BOX: SYSTEM REQUIREMENTS & TECH SPEC", 
            ha='center', va='center', color='#ffffff', fontsize=18, fontweight='bold')
    ax.text(7, 6.7, "Minimal Infrastructure Overhead • 100% Local Embeddings & Vector Operations", 
            ha='center', va='center', color='#8b949e', fontsize=11)

    cards = [
        {"x": 0.8, "y": 3.7, "w": 3.8, "h": 2.6, "title": "Compute & Hardware", "color": "#38bdf8",
         "specs": ["• OS: macOS (Apple Silicon / Intel) or Linux", "• RAM: 8 GB minimum (16 GB recommended)", "• Storage: 2 GB free disk space", "• GPU: Auto-detect (CPU fallback enabled)"]},
        {"x": 5.1, "y": 3.7, "w": 3.8, "h": 2.6, "title": "System Dependencies", "color": "#818cf8",
         "specs": ["• Python: 3.11+ (CPython)", "• ffmpeg: Audio extraction from video", "• Tesseract OCR: Optical text extraction", "• uv / pip: Fast package management"]},
        {"x": 9.4, "y": 3.7, "w": 3.8, "h": 2.6, "title": "API Services (Minimal)", "color": "#c084fc",
         "specs": ["• Groq API: High-speed LLM & Whisper v3", "• Tavily API: Live web search fallback", "• arXiv API: 100% free public scientific queries", "• Zero cloud DB costs: Local persistence"]},
        {"x": 0.8, "y": 0.6, "w": 3.8, "h": 2.6, "title": "AI & ML Libraries", "color": "#34d399",
         "specs": ["• LangGraph: Stateful multi-agent graph", "• sentence-transformers: all-MiniLM-L6-v2", "• cross-encoder: ms-marco-MiniLM-L-6-v2", "• PyTorch: Lightweight CPU/MPS tensor engine"]},
        {"x": 5.1, "y": 0.6, "w": 3.8, "h": 2.6, "title": "Storage & Vector DB", "color": "#f59e0b",
         "specs": ["• ChromaDB: Persistent vector collection", "• SQLite3: Pure Python WAL storage fallback", "• memory.db: Cross-thread hierarchical memory", "• Content-derived deterministic chunk IDs"]},
        {"x": 9.4, "y": 0.6, "w": 3.8, "h": 2.6, "title": "UI & Telemetry", "color": "#ec4899",
         "specs": ["• Streamlit: Modern SaaS Glassmorphism UI", "• ReportLab: Publication-grade PDF generator", "• Vanilla JS & HTML5: Zero-dependency web apps", "• Responsive port isolation (8501 / 8502)"]}
    ]

    for c in cards:
        rect = patches.FancyBboxPatch((c["x"], c["y"]), c["w"], c["h"], boxstyle="round,pad=0.12,rounding_size=0.18",
                                     linewidth=1.8, edgecolor=c["color"], facecolor='#161b22')
        ax.add_patch(rect)
        
        # Header
        ax.text(c["x"] + 0.25, c["y"] + c["h"] - 0.45, c["title"], ha='left', va='center', color=c["color"], fontsize=11, fontweight='bold')
        
        # Specs
        for idx, s in enumerate(c["specs"]):
            y_s = c["y"] + c["h"] - 0.95 - (idx * 0.42)
            ax.text(c["x"] + 0.25, y_s, s, ha='left', va='center', color='#e6edf3', fontsize=9.2, fontweight='500')

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "requirements_matrix.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created requirements_matrix.png")


def create_future_roadmap():
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=300)
    fig.patch.set_facecolor('#0d1117')
    ax.set_facecolor('#0d1117')
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    # Title
    ax.text(7, 7.1, "NEXUS BOX: STRATEGIC FUTURE ROADMAP", 
            ha='center', va='center', color='#ffffff', fontsize=18, fontweight='bold')
    ax.text(7, 6.7, "Evolution from Dual-Skill Desktop Hub to Distributed Enterprise Agent Grid", 
            ha='center', va='center', color='#8b949e', fontsize=11)

    phases = [
        {"phase": "PHASE 1 (Now)", "badge": "DEPLOYED", "color": "#10b981", "x": 0.6,
         "title": "Unified Core & Memory",
         "points": ["• Multimodal RAG Ingestion", "• 10 arXiv Deep Research", "• Dual Short/Long Memory", "• HTML5/CSS/JS Generator"]},
        {"phase": "PHASE 2 (Q1)", "badge": "IN PROGRESS", "color": "#38bdf8", "x": 3.8,
         "title": "GraphRAG & Multi-Swarm",
         "points": ["• Neo4j Knowledge Graph RAG", "• Multi-Agent Peer Debate", "• Real-Time Consensus Voting", "• Self-Calibrating Thresholds"]},
        {"phase": "PHASE 3 (Q2)", "badge": "PLANNED", "color": "#a855f7", "x": 7.0,
         "title": "Enterprise Connectors",
         "points": ["• Slack, Notion & Jira Sync", "• Role-Based Access Control", "• Milvus / Qdrant Enterprise Scale", "• On-Prem Air-Gapped LLMs"]},
        {"phase": "PHASE 4 (Q3-Q4)", "badge": "FUTURE", "color": "#f59e0b", "x": 10.2,
         "title": "Autonomous Execution Grid",
         "points": ["• Sandboxed Docker Code Runner", "• Full-Stack Cloud Deployment", "• Voice & Vision Real-Time Agent", "• Self-Healing Prompt Evolution"]}
    ]

    for p in phases:
        rect = patches.FancyBboxPatch((p["x"], 1.2), 3.0, 5.0, boxstyle="round,pad=0.15,rounding_size=0.2",
                                     linewidth=2, edgecolor=p["color"], facecolor='#161b22')
        ax.add_patch(rect)

        # Badge
        badge = patches.FancyBboxPatch((p["x"] + 0.2, 5.4), 2.6, 0.6, boxstyle="round,pad=0.08,rounding_size=0.12",
                                      facecolor=p["color"], edgecolor='none')
        ax.add_patch(badge)
        ax.text(p["x"] + 1.5, 5.75, p["phase"], ha='center', va='center', color='#0d1117', fontsize=9.5, fontweight='bold')
        ax.text(p["x"] + 1.5, 5.5, f"[{p['badge']}]", ha='center', va='center', color='#1e293b', fontsize=8.2, fontweight='bold')

        # Title
        ax.text(p["x"] + 1.5, 4.95, p["title"], ha='center', va='center', color='#ffffff', fontsize=11, fontweight='bold')

        # Points
        for idx, pt in enumerate(p["points"]):
            y_pt = 4.2 - (idx * 0.8)
            ax.text(p["x"] + 0.25, y_pt, pt, ha='left', va='center', color='#e6edf3', fontsize=9.5, fontweight='500')

    # Timeline bar at bottom
    bar = patches.FancyBboxPatch((0.8, 0.4), 12.4, 0.45, boxstyle="round,pad=0.05,rounding_size=0.1",
                                facecolor='#21262d', edgecolor='#30363d', lw=1)
    ax.add_patch(bar)
    ax.text(7.0, 0.62, "Continuous Evolution -> Enterprise Governance, Edge Acceleration & Cloud Native Orchestration",
            ha='center', va='center', color='#38bdf8', fontsize=9.5, fontweight='bold')

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "future_roadmap.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created future_roadmap.png")


if __name__ == "__main__":
    create_architecture_diagram()
    create_workflow_diagram()
    create_deep_research_workflow()
    create_requirements_matrix()
    create_future_roadmap()
    print("All presentation diagrams generated successfully!")
