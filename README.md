# ⚡ Nexus Box

> **Autonomous Multimodal Intelligence & Deep Agent Workspace**  
> Unified enterprise AI system merging Multimodal Knowledge RAG (PyMuPDF, OCR, Whisper, ChromaDB, persistent short/long-term memory) with Agentic Avenger Deep Research (10 arXiv papers, web intelligence synthesis, conditional PDF synthesis, and full-stack web engineering).

---

## Live Deployment

- **Render:** https://nexus-bot-5a2s.onrender.com

## 🌟 What is Nexus Box?

**Nexus Box** unites two agentic architectures into a single workspace:

### 1. 📚 Multimodal Knowledge RAG
* **Multi-Format Ingestion**: Ingests PDFs, images (Tesseract OCR), audio, and video (ffmpeg + Groq Whisper) into a unified vector store (ChromaDB with pure-Python SQLite fallback).
* **Corrective RAG (CRAG)**: Retrieval $\rightarrow$ Cross-encoder Reranking $\rightarrow$ LLM Judge $\rightarrow$ Web Search Fallback (Tavily).
* **Hierarchical Memory**:
  * **Short-Term Thread Memory**: Summary buffer retaining recent conversation turns verbatim while dynamically folding older turns into running summaries.
  * **Long-Term User Memory**: Shared memory bank across all user threads (Episodic, Semantic, Procedural, Self-Reflection) with an intelligent heuristic memory router.

### 2. 🔬 Deep Research (Agentic Avenger)
* **10 arXiv Papers**: Autonomous literature search and deep citation analysis.
* **5 Web Intelligence Sources**: Empirical benchmark verification and live state-of-the-art specs.
* **Line-by-Line Provenance**: Every factual claim and mathematical formula is linked to its proven source.
* **Conditional PDF Generation**: Compiles publication-ready reports with ReportLab when requested.
* **Full-Stack Web Engineering**: Dynamically designs complete HTML5, modern CSS, vanilla JavaScript apps with `backend.json` persistence directly on your Desktop (`~/Desktop/<project_name>/`).

---

## 🚀 Quickstart

Launch Nexus Box with a single command:

```bash
cd "/Users/sandeep/Desktop/nexus bot"
./run.sh
```

Then open your browser at:
👉 **[http://localhost:8501](http://localhost:8501)**

---

## 🧭 Navigating Nexus Box

Inside the UI:
1. **Module Switcher (Sidebar)**: Toggle between `📚 Knowledge RAG` and `🔬 Deep Research` with a single click.
2. **Deep Research Direct Access**: Click the **"🔬 Deep Research"** button in the header or sidebar to open the Agentic Avenger deep research interface.
3. **Conversations & Workspaces**: Enter your User ID to resume your workspace and all shared long-term memories.
