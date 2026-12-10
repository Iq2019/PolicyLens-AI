import uuid
import logging
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException
)

from backend.services.document_processing import process_document
from backend.logging_config import get_logger

router = APIRouter()
logger = get_logger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE = 20 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024


def validate_file_signature(extension, content):
    if extension == ".pdf":
        return content.startswith(b"%PDF-")

    if extension == ".docx":
        return content.startswith(b"PK")

    if extension == ".txt":
        return True

    return False


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    original_name = Path(file.filename or "document").name
    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported."
        )

    document_id = str(uuid.uuid4())
    safe_filename = document_id + extension
    destination = UPLOAD_DIR / safe_filename

    total_size = 0
    first_chunk = b""

    try:
        with destination.open("wb") as output:

            while True:
                chunk = await file.read(CHUNK_SIZE)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds the 20 MB upload limit."
                    )

                if not first_chunk:
                    first_chunk = chunk[:8]

                output.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if not validate_file_signature(extension, first_chunk):
            raise HTTPException(
                status_code=400,
                detail="File content does not match its extension."
            )

        result = process_document(
            str(destination),
            ocr=False
        )

        # Save upload metadata without storing document contents.
        try:
            from backend.database import record_document_upload

            record_document_upload(
                document_id=document_id,
                filename=original_name,
                file_type=extension,
                file_size_bytes=total_size,
                total_words=result["total_words"],
                total_chunks=result["total_chunks"]
            )

        except Exception:
            logger.exception(
                "Database metadata recording failed: id=%s",
                document_id
            )

        logger.info(
            "Document processed successfully: id=%s type=%s size=%s",
            document_id,
            extension,
            total_size
        )

        return {
            "status": "success",
            "document_id": document_id,
            "filename": original_name,
            "file_type": extension,
            "file_size_bytes": total_size,
            "total_words": result["total_words"],
            "total_chunks": result["total_chunks"]
        }

    except HTTPException:
        destination.unlink(missing_ok=True)
        raise

    except Exception:
        destination.unlink(missing_ok=True)

        logger.exception(
            "Document upload failed: id=%s",
            document_id
        )

        raise HTTPException(
            status_code=500,
            detail="Document processing failed. Check application logs."
        )

    finally:
        await file.close()
