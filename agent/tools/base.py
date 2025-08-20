from typing import Dict, Any

class BaseTool:
    name: str = "tool"
    description: str = ""
    input_schema: Dict[str,Any] = {}
    output_schema: Dict[str,Any] = {}
    safety: Dict[str,Any] = {}

    def run(self, **kwargs) -> dict:
        raise NotImplementedError
