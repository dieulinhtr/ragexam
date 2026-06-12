import os
import re
import pickle
import hashlib
from typing import List, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import (
    EMBEDDING_MODEL_PATH,
    VECTOR_DIR,
    FAISS_INDEX_PATH,
    CHUNKS_PATH,
    CHUNK_SIZE_WORDS,
    CHUNK_OVERLAP_WORDS,
    TOP_K,
)


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_into_chunks(text: str) -> List[str]:
    """
    Chunk theo word, có overlap. Đủ đơn giản, chạy nhanh, phù hợp thi.
    """
    text = normalize_text(text)
    words = text.split()
    if not words:
        return []

    chunks = []
    step = max(1, CHUNK_SIZE_WORDS - CHUNK_OVERLAP_WORDS)

    for start in range(0, len(words), step):
        end = start + CHUNK_SIZE_WORDS
        chunk = " ".join(words[start:end]).strip()
        if len(chunk) > 30:
            chunks.append(chunk)
        if end >= len(words):
            break

    return chunks


class RAGStore:
    def __init__(self):
        self.model = None
        self.index = None
        self.chunks: List[str] = []
        self.doc_id = None

    def load_model(self):
        if self.model is None:
            if not os.path.exists(EMBEDDING_MODEL_PATH):
                raise RuntimeError(
                    f"Không tìm thấy model local tại {EMBEDDING_MODEL_PATH}. "
                    "Hãy tải model trước khi thi."
                )
            self.model = SentenceTransformer(EMBEDDING_MODEL_PATH)
        return self.model

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        model = self.load_model()
        emb = model.encode(
            texts,
            batch_size=32,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        return emb.astype("float32")

    def build_from_text(self, text: str, doc_id: str | None = None) -> Tuple[str, int]:
        chunks = split_into_chunks(text)
        if not chunks:
            raise ValueError("Document rỗng hoặc không tạo được chunk.")

        if not doc_id:
            doc_id = hashlib.md5(text.encode("utf-8")).hexdigest()[:12]

        embeddings = self.embed_texts(chunks)
        dim = embeddings.shape[1]

        index = faiss.IndexFlatIP(dim)
        index.add(embeddings)

        self.index = index
        self.chunks = chunks
        self.doc_id = doc_id

        self.save()
        return doc_id, len(chunks)

    def save(self):
        os.makedirs(VECTOR_DIR, exist_ok=True)
        if self.index is not None:
            faiss.write_index(self.index, FAISS_INDEX_PATH)
        with open(CHUNKS_PATH, "wb") as f:
            pickle.dump(
                {
                    "doc_id": self.doc_id,
                    "chunks": self.chunks,
                },
                f,
            )

    def load(self) -> bool:
        if not (os.path.exists(FAISS_INDEX_PATH) and os.path.exists(CHUNKS_PATH)):
            return False

        self.index = faiss.read_index(FAISS_INDEX_PATH)
        with open(CHUNKS_PATH, "rb") as f:
            data = pickle.load(f)
        self.doc_id = data.get("doc_id")
        self.chunks = data.get("chunks", [])
        return True

    def is_ready(self) -> bool:
        return self.index is not None and len(self.chunks) > 0

    def retrieve(self, question: str, top_k: int = TOP_K) -> List[Tuple[str, float]]:
        if not self.is_ready():
            loaded = self.load()
            if not loaded:
                return []

        q_emb = self.embed_texts([question])
        k = min(top_k, len(self.chunks))
        scores, ids = self.index.search(q_emb, k)

        results = []
        for idx, score in zip(ids[0], scores[0]):
            if idx == -1:
                continue
            results.append((self.chunks[int(idx)], float(score)))
        return results
