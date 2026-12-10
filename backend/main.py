from fastapi import FastAPI
from backend.api.document_api import router
from backend.logging_config import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="PolicyLens AI API",
    description="Secure document processing backend",
    version="1.1.0"
)

app.include_router(
    router,
    prefix="/api/documents",
    tags=["Documents"]
)


@app.get("/")
def health_check():
    return {
        "status": "running",
        "application": "PolicyLens AI",
        "version": "1.1.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
