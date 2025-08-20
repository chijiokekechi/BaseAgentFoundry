from agent.llm.base import LLMClient
from typing import List, Dict, Any

class Planner:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    def plan(self, objective: str) -> Dict[str, Any]:
        sys = "You are a meticulous planner. Return JSON with steps:[{goal,tool?}]"
        user = f"Objective: {objective}"
        msg = self.llm.chat([
            {"role":"system","content":sys},
            {"role":"user","content":user},
        ], max_tokens=400)
        # Be robust: fall back if no JSON
        try:
            data = self.llm.extract_json(msg["text"])
        except Exception:
            data = {"steps":[{"goal":"Research topic","tool":"web_search"},{"goal":"Synthesize answer"}]}
        steps = data.get("steps") or [{"goal":"Synthesize answer"}]
        return {"steps": steps, "criteria": f"Address objective: {objective}"}
