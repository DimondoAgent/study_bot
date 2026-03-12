import fitz
from backend.rag.generator import generate_summary


def process_pdf(file_path: str, user_id: str) -> str:
    """Taking text to make notes."""
    try:
        doc = fitz.open(file_path)
        full_text = ""

        for page in doc:
            full_text += page.get_text()
        
        doc.close()

        if not full_text.strip():
            return "❌ No text in PDF"

        summary = generate_summary(full_text)
        return summary

    except Exception as e:
        return f"❌ Error reading PDF: {str(e)}"
    


def split_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list:
    """Splits text into smaller chunks with overlap."""
    chunks = []
    for i in range(0, len(text), chunk_size - chunk_overlap):
        chunks.append(text[i:i + chunk_size])
    return chunks
