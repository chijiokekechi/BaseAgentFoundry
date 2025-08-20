from typing import Any, Dict, List
from agent.core.budget import budget_exceeded
from agent.core.types import Thought
from agent.core.guardrails import Guardrails
from agent.llm.base import LLMClient
from agent.core.planner import Planner
from agent.core.critic import Critic
from agent.core.tool_router import ToolRouter
from agent.memory.embeddings import Embedder
from app.config import settings

class AgentController:
    def __init__(self, planner: Planner, critic: Critic, tools: ToolRouter, embedder: Embedder):
        self.planner = planner
        self.critic = critic
        self.tools = tools
        self.embedder = embedder
        self.guard = Guardrails(settings.allow_domains, settings.blocked_domains)
        self.llm: LLMClient = planner.llm  # same backend

    def run(self, objective: str, config: Dict[str, Any]) -> tuple[str, List[dict], List[dict]]:
        plan = self.planner.plan(objective)
        steps = plan["steps"]
        criteria = plan["criteria"]

        thoughts: List[Thought] = []
        artifacts: List[dict] = []
        final_answer = ""

        max_steps = int(config.get("max_steps", 10))

        for idx, step in enumerate(steps, start=1):
            if budget_exceeded(idx, max_steps):
                break

            # Compose retrieval query (very light for now)
            # TODO: integrate vector retrieval to augment context

            # Ask LLM what to do next in ReAct format
            sys = "Think step by step. If you need a tool, output JSON {rationale,action,action_input}. Else action:'THINK'."
            user = f"Objective: {objective}\nCurrent step: {step}"
            msg = self.llm.chat([{"role":"system","content":sys},{"role":"user","content":user}], max_tokens=500)

            try:
                parsed = self.llm.extract_json(msg["text"])
            except Exception:
                parsed = {"rationale":"Proceed without tools","action":"THINK"}

            action = parsed.get("action","THINK")
            action_input = parsed.get("action_input",{})

            obs = None
            if action != "THINK":
                if action == "browser_read":
                    # domain allowlist enforcement
                    url = action_input.get("url","")
                    if not self.guard.domain_allowed(url):
                        obs = {"error":"domain_blocked","url":url}
                    else:
                        obs, err = self.tools.invoke(action, action_input)
                        if err:
                            obs = {"error":"tool_error","message":str(err)}
                else:
                    obs, err = self.tools.invoke(action, action_input)
                    if err:
                        obs = {"error":"tool_error","message":str(err)}

            thought = Thought(step=idx, rationale=parsed.get("rationale",""), action=action,
                              action_input=action_input, observation=obs)
            thoughts.append(thought)

        # Synthesize final answer
        hist = [{
            "step": t.step,
            "rationale": t.rationale,
            "action": t.action,
            "observation": t.observation
        } for t in thoughts]
        sys = "Summarize the run in clear, actionable results with citations if present."
        user = f"Objective: {objective}\nHistory: {hist}"
        msg = self.llm.chat([{"role":"system","content":sys},{"role":"user","content":user}], max_tokens=600)
        final_answer = msg["text"]

        # Critic pass
        critique = self.critic.evaluate(summary=final_answer, criteria=criteria)
        if not critique.get("ok", True):
            final_answer += f"\n\n[Critic Notes]\n{critique.get('notes')}"

        return final_answer, [t.__dict__ for t in thoughts], artifacts
