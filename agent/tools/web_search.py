from typing import List, Dict, Any, Optional
import httpx
from agent.tools.base import BaseTool

class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Search the web via Bing Web Search API."
    input_schema = {"type":"object","properties":{"query":{"type":"string"}},"required":["query"]}
    output_schema = {"type":"object","properties":{"results":{"type":"array"}}}

    def __init__(self, api_key: Optional[str]):
        self.api_key = api_key
        self.endpoint = "https://api.bing.microsoft.com/v7.0/search"

    def run(self, query: str, **kwargs) -> dict:
        if not self.api_key:
            # Graceful fallback
            return {"results":[{"title":"Missing BING_API_KEY","url":"","snippet":"Set BING_API_KEY to enable web search."}]}
        params = {"q": query, "count": 5, "textDecorations": False, "textFormat": "Raw"}
        headers = {"Ocp-Apim-Subscription-Key": self.api_key}
        with httpx.Client(timeout=15.0) as client:
            r = client.get(self.endpoint, params=params, headers=headers)
            r.raise_for_status()
            data = r.json()
            web_pages = (data.get("webPages") or {}).get("value", [])
            results = [{"title": w.get("name"), "url": w.get("url"), "snippet": w.get("snippet")} for w in web_pages]
            return {"results": results}
