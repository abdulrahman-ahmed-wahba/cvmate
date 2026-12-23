import io

from docx import Document
from docx.shared import Inches, Pt

SECTIONS = [
    ("summary", "PROFESSIONAL SUMMARY"),
    ("skills", "TECHNICAL SKILLS"),
    ("projects", "PROJECTS"),
    ("experience", "EXPERIENCE"),
    ("education", "EDUCATION"),
]


def build_cv(data):
    doc = Document()
    for s in doc.sections:
        s.top_margin = s.bottom_margin = Inches(0.6)
        s.left_margin = s.right_margin = Inches(0.7)
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10.5)

    doc.add_heading(data.get("name", ""), level=0)
    doc.add_paragraph(data.get("contact", ""))

    for key, title in SECTIONS:
        content = data.get(key, "").strip()
        if not content:
            continue
        doc.add_heading(title, level=1)
        for line in content.splitlines():
            line = line.strip()
            if line.startswith("-"):
                doc.add_paragraph(line.lstrip("- "), style="List Bullet")
            elif line:
                doc.add_paragraph(line)

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
