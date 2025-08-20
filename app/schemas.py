from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Dict, Any
from datetime import datetime

class TaskConfig(BaseModel):
    max_steps: int = 10
    time_budget_s: int = 120
    token_budget: int = 20000
    enable_reflection: bool = True
    allow_tools: List[str] = ["web_search","browser_read","code_exec","git","file_manager"]
    guardrails: Dict[str, Any] = Field(default_factory=dict)

class TaskRequest(BaseModel):
    user_id: str = "anonymous"
    objective: str
    context: List[str] = Field(default_factory=list)
    artifacts: List[str] = Field(default_factory=list)
    config: TaskConfig = Field(default_factory=TaskConfig)

class ThoughtOut(BaseModel):
    step: int
    rationale: str
    action: Optional[str] = None
    action_input: Optional[dict] = None
    observation: Optional[dict] = None
    cost_tokens: int = 0
    latency_ms: int = 0

class TaskRunOut(BaseModel):
    run_id: str
    user_id: str
    objective: str
    status: Literal["queued","running","succeeded","failed"]
    final_answer: Optional[str] = None
    started_at: datetime
    finished_at: Optional[datetime] = None
    thoughts: List[ThoughtOut] = Field(default_factory=list)
    artifacts: List[dict] = Field(default_factory=list)
