import os
from pathlib import Path
from datetime import datetime, timezone

from sqlalchemy import (
    create_engine,
    Column,
    String,
    Integer,
    DateTime
)
from sqlalchemy.orm import declarative_base, sessionmaker

from backend.logging_config import get_logger

logger = get_logger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_DATABASE = DATA_DIR / "policylens.db"

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{DEFAULT_DATABASE}"
)

engine_options = {
    "pool_pre_ping": True
}

if DATABASE_URL.startswith("sqlite"):
    engine_options["connect_args"] = {
        "check_same_thread": False
    }

engine = create_engine(
    DATABASE_URL,
    **engine_options
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

Base = declarative_base()


class DocumentUpload(Base):
    __tablename__ = "document_uploads"

    document_id = Column(String(36), primary_key=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    total_words = Column(Integer, nullable=False)
    total_chunks = Column(Integer, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False
    )


def init_db():
    Base.metadata.create_all(bind=engine)


def record_document_upload(
    document_id,
    filename,
    file_type,
    file_size_bytes,
    total_words,
    total_chunks
):
    init_db()

    session = SessionLocal()

    try:
        record = DocumentUpload(
            document_id=document_id,
            filename=filename,
            file_type=file_type,
            file_size_bytes=file_size_bytes,
            total_words=total_words,
            total_chunks=total_chunks,
            created_at=datetime.now(timezone.utc)
        )

        session.add(record)
        session.commit()

        logger.info(
            "Upload metadata saved: document_id=%s",
            document_id
        )

        return True

    except Exception:
        session.rollback()
        logger.exception(
            "Could not save upload metadata: document_id=%s",
            document_id
        )
        raise

    finally:
        session.close()


def get_document_upload(document_id):
    init_db()
    session = SessionLocal()

    try:
        return session.query(DocumentUpload).filter_by(
            document_id=document_id
        ).first()

    finally:
        session.close()


def delete_document_upload(document_id):
    session = SessionLocal()

    try:
        record = session.query(DocumentUpload).filter_by(
            document_id=document_id
        ).first()

        if record:
            session.delete(record)
            session.commit()

        return record is not None

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def get_database_status():
    try:
        init_db()

        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")

        return {
            "status": "connected",
            "database": DATABASE_URL.split("://")[0]
        }

    except Exception:
        logger.exception("Database health check failed")

        return {
            "status": "error",
            "database": DATABASE_URL.split("://")[0]
        }



def get_upload_dashboard_summary(limit=5):
    """Return upload count and recent upload metadata for the dashboard."""
    init_db()
    session = SessionLocal()

    try:
        total_uploads = session.query(DocumentUpload).count()

        recent_records = (
            session.query(DocumentUpload)
            .order_by(DocumentUpload.created_at.desc())
            .limit(limit)
            .all()
        )

        recent_uploads = [
            {
                "Filename": record.filename,
                "Type": record.file_type,
                "Size (KB)": round(record.file_size_bytes / 1024, 2),
                "Words": record.total_words,
                "Chunks": record.total_chunks,
                "Uploaded": (
                    record.created_at.isoformat()
                    if record.created_at else ""
                )
            }
            for record in recent_records
        ]

        return {
            "total_uploads": total_uploads,
            "recent_uploads": recent_uploads
        }

    finally:
        session.close()
