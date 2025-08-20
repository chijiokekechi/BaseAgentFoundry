from typing import List, Optional
import httpx
import os
import re

class Embedder:
    def __init__(self, model: str, api_key: Optional[str]):
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required for embeddings")
        self.model = model
        self.api_key = api_key
        self.client = httpx.Client(timeout=30.0, headers={
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        })
        self.base_url = "https://api.openai.com/v1/embeddings"

    def redact(self, text: str) -> str:
        # very simple redactor to avoid embedding secrets
        text = re.sub(r"(api_?key|token|secret)\s*[:=]\s*\S+", "<REDACTED>", text, flags=re.I)
        return text

    def embed(self, texts: List[str]) -> List[List[float]]:
        texts = [self.redact(t) for t in texts]
        r = self.client.post(self.base_url, json={"model": self.model, "input": texts})
        r.raise_for_status()
        data = r.json()
        return [d["embedding"] for d in data["data"]]
