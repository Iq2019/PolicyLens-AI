import sys
from pathlib import Path

PROJECT_ROOT = Path("/work/PolicyLensAI")

if not PROJECT_ROOT.exists():
    PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.database import get_document_upload, delete_document_upload
import backend.api.document_api as document_api

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200

def test_unsupported_file_extension():
    response = client.post(
        "/api/documents/upload",
        files={"file": ("malware.exe", b"test content", "application/octet-stream")}
    )
    assert response.status_code == 400

def test_empty_file():
    response = client.post(
        "/api/documents/upload",
        files={"file": ("empty.txt", b"", "text/plain")}
    )
    assert response.status_code == 400

def test_invalid_pdf_signature():
    response = client.post(
        "/api/documents/upload",
        files={"file": ("invalid.pdf", b"not a real PDF", "application/pdf")}
    )
    assert response.status_code == 400

def test_file_size_limit():
    oversized_content = b"x" * (20 * 1024 * 1024 + 1)

    response = client.post(
        "/api/documents/upload",
        files={"file": ("oversized.txt", oversized_content, "text/plain")}
    )
    assert response.status_code == 413

def test_successful_upload_and_database_persistence(monkeypatch):
    monkeypatch.setattr(
        document_api,
        "process_document",
        lambda *args, **kwargs: {
            "total_words": 7,
            "total_chunks": 1
        }
    )

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "automated_test.txt",
                b"PolicyLens automated database integration test.",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "success"
    assert data["filename"] == "automated_test.txt"

    document_id = data["document_id"]

    try:
        record = get_document_upload(document_id)

        assert record is not None
        assert record.document_id == document_id
        assert record.filename == "automated_test.txt"
        assert record.total_words == 7
        assert record.total_chunks == 1
    finally:
        delete_document_upload(document_id)

        uploaded_file = (
            document_api.UPLOAD_DIR /
            f"{document_id}.txt"
        )
        uploaded_file.unlink(missing_ok=True)
