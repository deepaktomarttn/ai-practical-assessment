"""Filesystem paths for the API package and C2 assistant assets."""

from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent
DATA_DIR = BACKEND_DIR / "data"
DEFAULT_DATABASE_PATH = DATA_DIR / "tickets.db"
RAG_KNOWLEDGE_BASE_DIR = PROJECT_ROOT / "data" / "support_assistant_rag_knowledge_base"
RAG_INDEX_DIR = DATA_DIR / "rag_index"
CHROMA_PERSIST_DIR = DATA_DIR / "chroma"
