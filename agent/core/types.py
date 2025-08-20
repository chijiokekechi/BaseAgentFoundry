from typing import Optional, Literal, List, Dict, Any
from dataclasses import dataclass

@dataclass
class ToolSpec:
    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    safety: Dict[str, Any]

@dataclass
class Thought:
    step: int
    rationale: str
    action: Optional[str] = None
    action_input: Optional[Dict[str, Any]] = None
    observation: Optional[Dict[str, Any]] = None
    cost_tokens: int = 0
    latency_ms: int = 0
