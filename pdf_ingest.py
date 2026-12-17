from io import BytesIO
from pypdf import PdfReader

def extract_pdf(data):
    if len(data)>2_000_000 or not data.startswith(b"%PDF-"):
        raise ValueError("Expected a PDF under 2 MB")
    reader = PdfReader(BytesIO(data))
    if reader.is_encrypted or len(reader.pages)>20:
        raise ValueError("Encrypted PDFs and PDFs over 20 pages are unsupported")
    text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    if not text or len(text)>20000:
        raise ValueError("PDF must contain 1–20000 extractable characters")
    return text
