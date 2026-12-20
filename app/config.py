"""All settings live here and come from environment variables (or a local .env file)."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"

# ---- Database -------------------------------------------------------------
# Local default is a SQLite file. In production set DATABASE_URL to a hosted
# Postgres (e.g. Neon) so your data survives app restarts.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smartnivesh.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

# ---- Auth (JWT) -----------------------------------------------------------
JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-change-me")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60 * 24

# ---- LLM (any OpenAI-compatible chat API: Groq, Gemini, OpenAI, Ollama...) --
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
# Only needed for reasoning models such as gpt-oss ("low", "medium", "high"). Leave empty otherwise.
LLM_REASONING_EFFORT = os.getenv("LLM_REASONING_EFFORT", "")

# ---- Embeddings -----------------------------------------------------------
# "torch"   -> real sentence embeddings computed with PyTorch + Hugging Face transformers
# "hashing" -> tiny dependency-free fallback (used in tests / very low-memory hosts)
EMBEDDING_BACKEND = os.getenv("EMBEDDING_BACKEND", "torch")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
