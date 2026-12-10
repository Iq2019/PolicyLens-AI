
import os
from pathlib import Path

PROJECT_ROOT = Path("/work/PolicyLensAI")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

OPENAI_MODEL = "gpt-4.1-mini"
EMBEDDING_MODEL = "text-embedding-3-small"

DATABASE_URL = f"sqlite:///{PROJECT_ROOT}/data/policylens.db"

if not OPENAI_API_KEY:
    print("WARNING: OpenAI API key is not configured.")
