"""Generate the visual, low-text Nexus Box executive presentation in PowerPoint (.pptx)."""

import os
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

OUTPUT_FILE = Path("NexusBox_Presentation.pptx")
ASSETS_DIR = Path("presentation_assets")


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]  # Blank slide

    dark_bg = RGBColor(11, 15, 25)  # #0b0f19
    accent_blue = RGBColor(56, 189, 248)  # #38bdf8
    accent_purple = RGBColor(129, 140, 248)  # #818cf8
    text_muted = RGBColor(148, 163, 184)  # #94a3b8
    white = RGBColor(255, 255, 255)

    def set_slide_background(slide):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = dark_bg

    def add_header(slide, title_text, category_text):
        # Header category badge text
        tx_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.4))
        tf = tx_box.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = category_text.upper()
        p0.font.size = Pt(10)
        p0.font.bold = True
        p0.font.color.rgb = accent_blue

        # Main slide title
        p1 = tf.add_paragraph()
        p1.text = title_text
        p1.font.size = Pt(20)
        p1.font.bold = True
        p1.font.color.rgb = white

    # ==========================================
    # SLIDE 1: Title & Hero
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)
    s1.shapes.add_picture(
        str(ASSETS_DIR / "hero_cover.png"),
        Inches(0.5), Inches(0.4), width=Inches(12.333), height=Inches(6.7)
    )

    # ==========================================
    # SLIDE 2: Architecture Blueprint
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2)
    add_header(s2, "5-Tier Autonomous System Architecture", "System Blueprint")
    s2.shapes.add_picture(
        str(ASSETS_DIR / "architecture_diagram.png"),
        Inches(0.8), Inches(1.2), width=Inches(11.733), height=Inches(5.8)
    )

    # ==========================================
    # SLIDE 3: CRAG Workflow
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_header(s3, "Corrective RAG (CRAG) Retrieval & Decision Loop", "Workflow Architecture")
    s3.shapes.add_picture(
        str(ASSETS_DIR / "workflow_diagram.png"),
        Inches(0.8), Inches(1.2), width=Inches(11.733), height=Inches(5.8)
    )

    # ==========================================
    # SLIDE 4: Deep Research & Code Engine Workflow
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4)
    add_header(s4, "Agentic Avenger: 10 arXiv Papers & Full-Stack Web Engine", "Deep Agent Workflow")
    s4.shapes.add_picture(
        str(ASSETS_DIR / "deep_research_workflow.png"),
        Inches(0.8), Inches(1.2), width=Inches(11.733), height=Inches(5.8)
    )

    # ==========================================
    # SLIDE 5: Requirements & Technical Specification
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_header(s5, "Minimal Infrastructure Overhead & Zero-API Local Vector Search", "System Requirements")
    s5.shapes.add_picture(
        str(ASSETS_DIR / "requirements_matrix.png"),
        Inches(0.8), Inches(1.2), width=Inches(11.733), height=Inches(5.8)
    )

    # ==========================================
    # SLIDE 6: Future Scope & Strategic Roadmap
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_header(s6, "Strategic Evolution: From Desktop Hub to Enterprise Agent Grid", "Future Scope & Roadmap")
    s6.shapes.add_picture(
        str(ASSETS_DIR / "future_roadmap.png"),
        Inches(0.8), Inches(1.2), width=Inches(11.733), height=Inches(5.8)
    )

    prs.save(OUTPUT_FILE)
    print(f"Presentation saved successfully to: {OUTPUT_FILE}")


if __name__ == "__main__":
    build_presentation()
