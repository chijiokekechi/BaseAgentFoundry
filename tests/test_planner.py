from agent.llm.mock import MockLLM
from agent.core.planner import Planner

def test_planner_basic():
    llm = MockLLM()
    planner = Planner(llm=llm)
    plan = planner.plan("Build a CSV deduper")
    assert "steps" in plan and len(plan["steps"]) >= 1
