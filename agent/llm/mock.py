from typing import List, Dict, Any
from agent.llm.base import BaseLLM

class MockLLM(BaseLLM):
    def __init__(self, canned: Dict[str,str]|None=None):
        self.canned = canned or {}

    def chat(self, messages: List[Dict[str,str]], tools_schema: list|None=None, max_tokens: int=512, temperature: float=0.2) -> Dict[str, Any]:
        user = messages[-1]["content"]
        if "planner" in (messages[0]["content"].lower() if messages else ""):
            return {"text": "{\"steps\":[{\"goal\":\"Find approach\",\"tool\":\"web_search\"},{\"goal\":\"Write script\"},{\"goal\":\"Summarize\"}]}"}
        if "THINK" in user or "Current step" in user:
            return {"text": "{\"rationale\":\"Search for patterns\",\"action\":\"THINK\"}"}
        return {"text": "Done."}
