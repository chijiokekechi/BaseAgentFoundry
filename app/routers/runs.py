from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import TaskRun, Thought, Artifact
from app.schemas import TaskRequest, TaskRunOut, ThoughtOut
from agent.core.controller import AgentController
from agent.core.planner import Planner
from agent.core.critic import Critic
from agent.core.tool_router import ToolRouter
from agent.llm.openai_client import OpenAIClient
from agent.memory.embeddings import Embedder
from agent.memory.faiss_store import FaissVectorStore
from agent.memory.qdrant_store import QdrantVectorStore
from app.config import settings
from utils.logging import get_logger
from datetime import datetime
import uuid

router = APIRouter(prefix="/runs", tags=["runs"])
log = get_logger(__name__)

def get_vector_store():
    if settings.vector_backend.lower() == "qdrant":
        return QdrantVectorStore(settings.qdrant_url)
    return FaissVectorStore()

@router.post("/tasks", response_model=TaskRunOut)
def create_and_run_task(req: TaskRequest, db: Session = Depends(get_db)):
    run_id = uuid.uuid4().hex[:16]

    run = TaskRun(
        run_id=run_id,
        user_id=req.user_id,
        objective=req.objective,
        status="running",
        config_json=req.config.model_dump(),
        started_at=datetime.utcnow(),
    )
    db.add(run)
    db.commit()

    try:
        llm = OpenAIClient(model=settings.chat_model, api_key=settings.openai_api_key)
        embedder = Embedder(model=settings.embedding_model, api_key=settings.openai_api_key)
        vec = get_vector_store()

        planner = Planner(llm=llm)
        critic = Critic(llm=llm)
        tools = ToolRouter(vec_store=vec, embedder=embedder)

        controller = AgentController(planner=planner, critic=critic, tools=tools, embedder=embedder)

        final_answer, thoughts, artifacts = controller.run(
            objective=req.objective,
            config=req.config.model_dump(),
        )

        run.final_answer = final_answer
        run.status = "succeeded"
        run.finished_at = datetime.utcnow()
        db.add(run)
        for t in thoughts:
            db.add(Thought(
                run_id=run_id,
                step=t["step"],
                rationale=t["rationale"],
                action=t.get("action"),
                action_input=t.get("action_input"),
                observation=t.get("observation"),
                cost_tokens=t.get("cost_tokens", 0),
                latency_ms=t.get("latency_ms", 0),
            ))
        for a in artifacts:
            db.add(Artifact(
                run_id=run_id,
                uri=a["uri"],
                kind=a["kind"],
                bytes_len=a.get("bytes_len", 0),
                sha256=a.get("sha256"),
                meta_json=a.get("meta", {}),
            ))
        db.commit()

    except Exception as e:
        log.exception("Run failed", error=str(e))
        run.status = "failed"
        run.finished_at = datetime.utcnow()
        db.add(run)
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))

    return TaskRunOut(
        run_id=run.run_id,
        user_id=run.user_id,
        objective=run.objective,
        status=run.status, final_answer=run.final_answer,
        started_at=run.started_at, finished_at=run.finished_at,
        thoughts=[ThoughtOut(
            step=t.step, rationale=t.rationale, action=t.action,
            action_input=t.action_input, observation=t.observation,
            cost_tokens=t.cost_tokens, latency_ms=t.latency_ms
        ) for t in run.thoughts],
        artifacts=[{"uri": a.uri, "kind": a.kind, "bytes_len": a.bytes_len, "sha256": a.sha256, "meta": a.meta_json} for a in run.artifacts],
    )

@router.get("/{run_id}", response_model=TaskRunOut)
def get_run(run_id: str, db: Session = Depends(get_db)):
    run = db.query(TaskRun).filter(TaskRun.run_id==run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return TaskRunOut(
        run_id=run.run_id,
        user_id=run.user_id,
        objective=run.objective,
        status=run.status, final_answer=run.final_answer,
        started_at=run.started_at, finished_at=run.finished_at,
        thoughts=[ThoughtOut(
            step=t.step, rationale=t.rationale, action=t.action,
            action_input=t.action_input, observation=t.observation,
            cost_tokens=t.cost_tokens, latency_ms=t.latency_ms
        ) for t in run.thoughts],
        artifacts=[{"uri": a.uri, "kind": a.kind, "bytes_len": a.bytes_len, "sha256": a.sha256, "meta": a.meta_json} for a in run.artifacts],
    )
