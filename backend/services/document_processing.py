
import re
import uuid
import shutil
from pathlib import Path
from typing import List, Dict, Any

import pymupdf
import docx


def extract_text(file_path: str, ocr: bool = False) -> str:
    """
    Extract text from PDF, DOCX and TXT files.

    OCR is optional and requires Tesseract and
    pytesseract to be installed.
    """

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    if extension == ".pdf":

        extracted_pages = []

        with pymupdf.open(file_path) as pdf:

            for page in pdf:

                page_text = page.get_text("text").strip()

                if not page_text and ocr:

                    if shutil.which("tesseract") is None:
                        raise RuntimeError(
                            "OCR requested, but Tesseract is not installed."
                        )

                    try:
                        import pytesseract
                        from PIL import Image
                        from io import BytesIO

                    except ImportError as error:
                        raise RuntimeError(
                            "OCR requires pytesseract and Pillow."
                        ) from error

                    pixmap = page.get_pixmap(
                        matrix=pymupdf.Matrix(2, 2),
                        alpha=False
                    )

                    image = Image.open(
                        BytesIO(pixmap.tobytes("png"))
                    )

                    page_text = pytesseract.image_to_string(image)

                extracted_pages.append(page_text)

        text = "\n".join(extracted_pages)

    elif extension == ".docx":

        document = docx.Document(file_path)

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        table_text = []

        for table in document.tables:
            for row in table.rows:
                cells = [
                    cell.text.strip()
                    for cell in row.cells
                ]
                table_text.append(" | ".join(cells))

        text = "\n".join(paragraphs + table_text)

    elif extension == ".txt":

        text = file_path.read_text(
            encoding="utf-8-sig",
            errors="replace"
        )

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    if not text.strip():
        raise ValueError(
            "No text could be extracted from the document."
        )

    return text


def clean_text(text: str) -> str:
    """
    Normalize extracted document text without
    deleting valid characters.
    """

    text = text.replace("\x00", " ")
    text = text.replace("\u00a0", " ")

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def chunk_text(
    text: str,
    chunk_size: int = 1200,
    overlap: int = 200
) -> List[str]:
    """
    Split text into overlapping character-based chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid overlap configuration.")

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        # Prefer ending at a word boundary
        if end < len(text):
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def process_document(
    file_path: str,
    ocr: bool = False,
    chunk_size: int = 1200,
    overlap: int = 200
) -> Dict[str, Any]:
    """
    Complete document processing pipeline:
    extraction, cleaning, chunking and metadata.
    """

    file_path = Path(file_path)

    raw_text = extract_text(
        str(file_path),
        ocr=ocr
    )

    text = clean_text(raw_text)

    chunks = chunk_text(
        text,
        chunk_size=chunk_size,
        overlap=overlap
    )

    if not chunks:
        raise ValueError("Document produced no usable chunks.")

    return {
        "document_id": str(uuid.uuid4()),
        "filename": file_path.name,
        "file_type": file_path.suffix.lower(),
        "full_text": text,
        "chunks": chunks,
        "total_characters": len(text),
        "total_words": len(text.split()),
        "total_chunks": len(chunks),
        "ocr_requested": ocr
    }
