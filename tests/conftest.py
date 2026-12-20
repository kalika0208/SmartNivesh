"""Test settings: temporary SQLite DB, tiny hashing embeddings, no real LLM calls."""
import os
import tempfile

_db_file = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_db_file}"
os.environ["EMBEDDING_BACKEND"] = "hashing"
os.environ["LLM_API_KEY"] = ""
os.environ["JWT_SECRET"] = "test-secret"
