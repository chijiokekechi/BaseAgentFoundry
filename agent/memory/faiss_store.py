from typing import List, Dict, Any
import faiss, numpy as np
import hashlib

class FaissVectorStore:
    def __init__(self):
        self.index = None
        self.payloads: list[dict] = []

    def _ensure(self, dim: int):
        if self.index is None:
            self.index = faiss.IndexFlatIP(dim)

    def upsert(self, doc_id: str, text: str, metadata: Dict[str,Any]) -> str:
        vec = np.array([metadata.pop("_embedding")], dtype="float32")
        self._ensure(vec.shape[1])
        self.index.add(vec)
        self.payloads.append({"doc_id": doc_id, "text": text, **metadata})
        return doc_id

    def search(self, query: str, top_k: int=8, filters: Dict[str,Any]|None=None) -> List[Dict[str,Any]]:
        vec = np.array([filters.get("_embedding")], dtype="float32") if filters and filters.get("_embedding") is not None else None
        if vec is None or self.index is None or self.index.ntotal == 0:
            return []
        scores, idxs = self.index.search(vec, top_k)
        results = []
        for i, score in zip(idxs[0], scores[0]):
            if i == -1:
                continue
            payload = self.payloads[i]
            results.append({"score": float(score), "payload": payload})
        return results
