"""Autonomous Research & Professional PDF Generator for Agentic Avenger.

Powered by the Antigravity Deep Research Core.
"""

from __future__ import annotations

import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.platypus import HRFlowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer
    _HAVE_REPORTLAB = True
except ImportError:
    _HAVE_REPORTLAB = False

from config import REPORTS_DIR


def sanitize_filename(name: str) -> str:
    """Sanitize topic name for filesystem storage."""
    clean = re.sub(r"[^a-zA-Z0-9_\-.]+", "_", name.lower()).strip("_")
    return clean[:45] if clean else "research_report"


def format_markdown_for_reportlab(text: str) -> str:
    """Convert common markdown elements to ReportLab compatible markup."""
    # Handle markdown links [text](url) -> <a href="url"><u>text</u></a>
    def replace_link(match: re.Match) -> str:
        label = match.group(1)
        url = match.group(2)
        return f'<a href="{url}"><font color="#0284c7"><u>{label}</u></font></a>'

    # Escape raw XML entities first
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # Convert bold **text** to <b>text</b>
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    # Convert italic *text* or _text_ to <i>text</i>
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", text)
    text = re.sub(r"_([^_]+)_", r"<i>\1</i>", text)
    # Convert inline code `code` to <font color="#0284c7"><b>code</b></font>
    text = re.sub(r"`([^`]+)`", r'<font color="#0284c7"><b>\1</b></font>', text)
    # Convert links
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", replace_link, text)
    return text


def build_pdf_document(
    title: str,
    topic: str,
    sections: List[Dict[str, str]],
    output_path: Path,
) -> Path:
    """Generate an executive-level multi-page PDF document using ReportLab."""
    if not _HAVE_REPORTLAB:
        md_text = f"# {title}\n\n" + "\n\n".join([f"## {s['heading']}\n{s['content']}" for s in sections])
        output_path.write_text(md_text, encoding="utf-8")
        return output_path

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=26,
        textColor=HexColor("#0f172a"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=HexColor("#64748b"),
        spaceAfter=12,
    )
    h1_style = ParagraphStyle(
        "SectionH1",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=HexColor("#0369a1"),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True,
    )
    h2_style = ParagraphStyle(
        "SectionH2",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=HexColor("#1e293b"),
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14.5,
        textColor=HexColor("#334155"),
        spaceAfter=6,
    )
    bullet_style = ParagraphStyle(
        "BulletItem",
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4,
    )

    story = []
    story.append(Paragraph(format_markdown_for_reportlab(title), title_style))
    now_str = datetime.now(timezone.utc).strftime("%B %d, %Y")
    meta_line = f"Agentic Avenger &bull; Deep Agent &bull; Powered by Antigravity Deep Research Core &bull; {now_str}"
    story.append(Paragraph(meta_line, subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=HexColor("#0284c7"), spaceAfter=14))

    for idx, sec in enumerate(sections, start=1):
        heading = sec.get("heading", f"Section {idx}")
        content = sec.get("content", "").strip()
        story.append(Paragraph(format_markdown_for_reportlab(f"{idx}. {heading}"), h1_style))

        paragraphs = content.split("\n\n")
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            lines = para.split("\n")
            for line in lines:
                line_str = line.strip()
                if not line_str:
                    continue
                if line_str.startswith("### "):
                    story.append(Paragraph(format_markdown_for_reportlab(line_str[4:]), h2_style))
                elif line_str.startswith("- ") or line_str.startswith("* ") or line_str.startswith("• "):
                    clean_line = line_str.lstrip("-*• ")
                    story.append(Paragraph(f"&bull; {format_markdown_for_reportlab(clean_line)}", bullet_style))
                elif re.match(r"^\d+\.\s+", line_str):
                    story.append(Paragraph(format_markdown_for_reportlab(line_str), bullet_style))
                else:
                    story.append(Paragraph(format_markdown_for_reportlab(line_str), body_style))
            
            story.append(Spacer(1, 4))

        story.append(Spacer(1, 8))

    doc.build(story)
    return output_path
