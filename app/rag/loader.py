"""Step 1 of RAG: read the knowledge-base files and cut them into small chunks."""
from pathlib import Path

from app.config import KNOWLEDGE_DIR


def chunk_text(text: str, max_chars: int = 700) -> list[str]:
    """Group paragraphs into chunks of about max_chars.

    The last paragraph of a chunk is repeated at the start of the next one (overlap),
    so an idea that sits on a boundary is not cut in half.
    """
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current: list[str] = []
    size = 0
    for para in paragraphs:
        if current and size + len(para) > max_chars:
            chunks.append("\n\n".join(current))
            current = [current[-1]]  # overlap
            size = len(current[0])
        current.append(para)
        size += len(para)
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def load_chunks(kb_dir: Path = KNOWLEDGE_DIR) -> list[dict]:
    """Return [{"source": "mutual_funds", "text": "..."}, ...] for every .md file."""
    chunks: list[dict] = []
    for path in sorted(Path(kb_dir).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = path.stem.replace("_", " ").title()
        if text.startswith("# "):
            title = text.splitlines()[0][2:].strip()
        for chunk in chunk_text(text):
            # put the title in every chunk so each one is understandable on its own
            chunks.append({"source": path.stem, "text": f"{title}: {chunk}"})
    return chunks
