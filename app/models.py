from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, JSON, Text
from datetime import datetime
from app.db import Base

class TaskRun(Base):
    __tablename__ = "task_runs"
    run_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(64))
    objective: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default="running")
    config_json: Mapped[dict] = mapped_column(JSON, default=dict)
    final_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    thoughts: Mapped[list["Thought"]] = relationship("Thought", back_populates="run", cascade="all, delete-orphan")
    artifacts: Mapped[list["Artifact"]] = relationship("Artifact", back_populates="run", cascade="all, delete-orphan")

class Thought(Base):
    __tablename__ = "thoughts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(String(64), ForeignKey("task_runs.run_id"))
    step: Mapped[int] = mapped_column(Integer)
    rationale: Mapped[str] = mapped_column(Text)
    action: Mapped[str | None] = mapped_column(String(64), nullable=True)
    action_input: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    observation: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    cost_tokens: Mapped[int] = mapped_column(Integer, default=0)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)

    run: Mapped["TaskRun"] = relationship("TaskRun", back_populates="thoughts")

class Artifact(Base):
    __tablename__ = "artifacts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(String(64), ForeignKey("task_runs.run_id"))
    uri: Mapped[str] = mapped_column(String(512))
    kind: Mapped[str] = mapped_column(String(64))
    bytes_len: Mapped[int] = mapped_column(Integer, default=0)
    sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    meta_json: Mapped[dict] = mapped_column(JSON, default=dict)

    run: Mapped["TaskRun"] = relationship("TaskRun", back_populates="artifacts")
