"""Step 2 of RAG: turn text into vectors (embeddings).

Similar meaning -> vectors that point in a similar direction, so we can search by meaning.
"""
import re
import zlib
from functools import lru_cache

import numpy as np

from app.config import EMBEDDING_BACKEND, EMBEDDING_MODEL


class TorchEmbedder:
    """Sentence embeddings computed by hand with PyTorch.

    This is exactly what the `sentence-transformers` library does inside:
      tokenize -> run the transformer -> mean-pool the token vectors -> L2-normalise.
    """

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        import torch
        from transformers import AutoModel, AutoTokenizer

        self.torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        self.model.eval()  # inference mode (turns off dropout)

    def embed(self, texts: list[str], batch_size: int = 16) -> np.ndarray:
        torch = self.torch
        outputs = []
        for start in range(0, len(texts), batch_size):
            batch_texts = texts[start:start + batch_size]
            batch = self.tokenizer(
                batch_texts, padding=True, truncation=True, max_length=256, return_tensors="pt"
            )
            with torch.no_grad():  # no gradients needed, we are not training
                out = self.model(**batch)

            token_vectors = out.last_hidden_state                   # (batch, tokens, hidden)
            mask = batch["attention_mask"].unsqueeze(-1).float()    # 1 for real tokens, 0 for padding
            summed = (token_vectors * mask).sum(dim=1)              # add up real tokens only
            counts = mask.sum(dim=1).clamp(min=1e-9)                # how many real tokens
            sentence_vectors = summed / counts                      # mean pooling
            sentence_vectors = torch.nn.functional.normalize(sentence_vectors, p=2, dim=1)
            outputs.append(sentence_vectors.numpy())
        return np.vstack(outputs)


class HashingEmbedder:
    """Tiny fallback: bag-of-words hashed into a fixed-size vector. No model download.

    Matches on shared words only (no real 'meaning'), so it is for tests / low-memory hosts.
    """

    def __init__(self, dim: int = 512):
        self.dim = dim

    def embed(self, texts: list[str]) -> np.ndarray:
        matrix = np.zeros((len(texts), self.dim), dtype=np.float32)
        for row, text in enumerate(texts):
            for token in re.findall(r"[a-z0-9]+", text.lower()):
                matrix[row, zlib.crc32(token.encode()) % self.dim] += 1.0
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        return matrix / np.clip(norms, 1e-9, None)


@lru_cache(maxsize=1)
def get_embedder():
    if EMBEDDING_BACKEND == "hashing":
        return HashingEmbedder()
    return TorchEmbedder()
