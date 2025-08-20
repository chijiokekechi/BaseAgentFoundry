from typing import List, Dict, Any, Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import httpx
from agent.llm.base import BaseLLM

class OpenAIClient(BaseLLM):
    def __init__(self, model: str, api_key: Optional[str]):
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required")
        self.model = model
        self.api_key = api_key
        self.client = httpx.Client(timeout=30.0, headers={
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        })
        self.base_url = "https://api.openai.com/v1/chat/completions"

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8),
           retry=retry_if_exception_type(httpx.HTTPError))
    def chat(self, messages: List[Dict[str, str]], tools_schema: list|None=None, max_tokens: int=512, temperature: float=0.2) -> Dict[str, Any]:
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        r = self.client.post(self.base_url, json=payload)
        r.raise_for_status()
        data = r.json()
        text = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        return {"text": text, "usage": usage}
