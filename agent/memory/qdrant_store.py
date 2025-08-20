from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import hashlib

class QdrantVectorStore:
    def __init__(self, url: str, collection: str = "agent_memory"):
        self.client = QdrantClient(url=url)
        self.collection = collection
        # Create collection if not exists (assume 1536 dims for text-embedding-3-small)
        if self.collection not in [c.name for c in self.client.get_collections().collections]:
            self.client.recreate_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE)
            )

    def upsert(self, doc_id: str, text: str, metadata: Dict[str,Any]) -> str:
        vec = metadata.pop("_embedding")
        pid = int(hashlib.sha1(doc_id.encode()).hexdigest(), 16) % (10**12)
        self.client.upsert(collection_name=self.collection, points=[
            PointStruct(id=pid, vector=vec, payload={"text": text, **metadata})
        ])
        return doc_id

    def search(self, query: str, top_k: int=8, filters: Dict[str,Any]|None=None) -> List[Dict[str,Any]]:
        # For simplicity, expect caller to pass _embedding in filters
        vec = filters.get("_embedding") if filters else None
        if vec is None:
            return []
        res = self.client.search(collection_name=self.collection, query_vector=vec, limit=top_k)
        return [{"score": r.score, "payload": r.payload} for r in res]
