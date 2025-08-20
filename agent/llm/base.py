from typing import List, Dict, Any, Protocol
import json

class LLMClient(Protocol):
    def chat(self, messages: List[Dict[str,str]], tools_schema: list|None=None, max_tokens: int=512, temperature: float=0.2) -> Dict[str, Any]: ...
    def extract_json(self, text: str) -> dict: ...

class BaseLLM:
    def extract_json(self, text: str) -> dict:
        text = text.strip()
        # Try to find first {...} block
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start:end+1])
        return json.loads(text)  # fallback
