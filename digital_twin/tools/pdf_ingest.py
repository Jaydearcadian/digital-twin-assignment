"""
PDF ingestion support for the digital twin knowledge base.
Parses PDF files and extracts text for embedding.

Requires: pip install pymupdf  (or PyPDF2 as fallback)
"""

from pathlib import Path


def ingest_pdf(file_path: str, output_dir: str | None = None) -> str:
    """
    Extract text from a PDF and save as a .txt file in the knowledge directory.
    Returns a summary of what was ingested.
    """
    path = Path(file_path)
    if not path.exists():
        return f"Error: file not found: {file_path}"

    if path.suffix.lower() != ".pdf":
        return f"Error: not a PDF file: {file_path}"

    if output_dir is None:
        output_dir = str(Path(__file__).parent.parent.parent / "knowledge")

    text = _extract_text(path)

    output_path = Path(output_dir) / f"pdf_{path.stem}.txt"
    output_path.write_text(text, encoding="utf-8")
    return f"Extracted {len(text)} characters from PDF. Saved to {output_path.name}"


def _extract_text(path: Path) -> str:
    """Try pymupdf first, fall back to PyPDF2."""
    try:
        import fitz  # pymupdf
        doc = fitz.open(str(path))
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
    except ImportError:
        pass

    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(str(path))
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    except ImportError:
        return (
            "Error: PDF extraction requires pymupdf or PyPDF2. "
            "Install with: pip install pymupdf"
        )
