from agent.llm.mock import MockLLM
from agent.core.planner import Planner
from agent.core.critic import Critic
from agent.core.controller import AgentController
from agent.core.tool_router import ToolRouter
from agent.memory.embeddings import Embedder
from agent.memory.faiss_store import FaissVectorStore
import os

def test_controller_smoke(monkeypatch):
    # Avoid needing real OpenAI in tests by monkeypatching Embedder
    class DummyEmbedder:
        def embed(self, texts): return [[0.0]*8 for _ in texts]
    embedder = DummyEmbedder()

    # MockLLM for deterministic outputs
    llm = MockLLM()
    planner = Planner(llm=llm)
    critic = Critic(llm=llm)
    tools = ToolRouter(vec_store=FaissVectorStore(), embedder=embedder)

    agent = AgentController(planner=planner, critic=critic, tools=tools, embedder=embedder)
    final, thoughts, arts = agent.run("Create a Python CSV deduper", {"max_steps": 3})
    assert isinstance(final, str)
    assert len(thoughts) >= 1
