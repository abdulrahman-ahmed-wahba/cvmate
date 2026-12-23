import io

from docx import Document
from pypdf import PdfReader

MAX_BYTES = 5 * 1024 * 1024


class CVReadError(Exception):
    pass


def extract_text(data, filename):
    if len(data) > MAX_BYTES:
        raise CVReadError("The file is larger than 5 MB.")

    name = filename.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                lines += [cell.text for cell in row.cells]
        text = "\n".join(lines)
    elif name.endswith(".txt"):
        text = data.decode("utf-8", errors="ignore")
    else:
        raise CVReadError("Please upload a PDF, DOCX or TXT file.")

    if len(text.strip()) < 100:
        raise CVReadError("Could not find enough text. Is it a scanned image?")
    return text.strip()
