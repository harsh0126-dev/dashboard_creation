import pdfplumber
from docx import Document


def extract_brd_text(path: str) -> str:
    """
    Extract text from a BRD file (.pdf or .docx)
    """

    # PDF handling
    if path.lower().endswith(".pdf"):
        text = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
        return "\n".join(text)

    # DOCX handling
    if path.lower().endswith(".docx"):
        doc = Document(path)
        return "\n".join(
            p.text for p in doc.paragraphs if p.text.strip()
        )

    # Unsupported file
    raise ValueError("Unsupported BRD format. Only PDF and DOCX allowed.")
