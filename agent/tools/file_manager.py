from typing import Dict, Any
import os, tempfile

from agent.tools.base import BaseTool

class FileManagerTool(BaseTool):
    name = "file_manager"
    description = "Read/write files within a sandboxed workspace directory."
    input_schema = {"type":"object","properties":{"op":{"type":"string"},"path":{"type":"string"},"content":{"type":"string"}},"required":["op","path"]}
    output_schema = {"type":"object","properties":{"status":{"type":"string"},"bytes":{"type":"integer"},"content":{"type":"string"}}}

    def __init__(self, root: str|None=None):
        self.root = root or tempfile.mkdtemp(prefix="agent-fs-")

    def _full(self, rel: str) -> str:
        rel = rel.lstrip("/").replace("..","_")
        return os.path.join(self.root, rel)

    def run(self, op: str, path: str, content: str|None=None, **kwargs) -> dict:
        full = self._full(path)
        if op == "write":
            os.makedirs(os.path.dirname(full), exist_ok=True)
            data = content.encode("utf-8")
            with open(full, "wb") as f:
                f.write(data)
            return {"status":"ok","bytes":len(data)}
        elif op == "read":
            if not os.path.exists(full): return {"status":"not_found","bytes":0,"content":""}
            with open(full, "rb") as f:
                data = f.read()
            try:
                return {"status":"ok","bytes":len(data),"content":data.decode("utf-8")}
            except Exception:
                return {"status":"ok","bytes":len(data),"content":"<binary>"}
        else:
            return {"status":"unsupported","bytes":0}
