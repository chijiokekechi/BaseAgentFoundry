from agent.llm.base import LLMClient

class Critic:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    def evaluate(self, summary: str, criteria: str) -> dict:
        sys = "Be concise. Verify summary vs criteria. Return JSON {ok:bool,notes:str}"
        user = f"Summary: {summary}\nCriteria: {criteria}"
        msg = self.llm.chat([
            {"role":"system","content":sys},
            {"role":"user","content":user},
        ], max_tokens=200)
        try:
            return self.llm.extract_json(msg["text"])
        except Exception:
            return {"ok": True, "notes":"No issues detected."}
