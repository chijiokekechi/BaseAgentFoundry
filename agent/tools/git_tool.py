from typing import Dict, Any
import subprocess, tempfile, os, shutil
from agent.tools.base import BaseTool

class GitTool(BaseTool):
    name = "git"
    description = "Read-only git operations: clone and list files or read file content."
    input_schema = {"type":"object","properties":{"repo_url":{"type":"string"},"op":{"type":"string"},"path":{"type":"string"}},"required":["repo_url","op"]}
    output_schema = {"type":"object","properties":{"output":{"type":"string"}}}

    def run(self, repo_url: str, op: str, path: str|None=None, **kwargs) -> dict:
        work = tempfile.mkdtemp(prefix="git-tool-")
        try:
            subprocess.check_call(["git","clone","--depth","1",repo_url,work], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if op == "ls":
                files = []
                for root, _, fns in os.walk(work):
                    for f in fns:
                        files.append(os.path.relpath(os.path.join(root,f), work))
                return {"output":"\n".join(sorted(files)[:5000])}
            elif op == "read":
                if not path: return {"output": "path required"}
                full = os.path.join(work, path)
                if not os.path.exists(full): return {"output":"not found"}
                with open(full, "r", encoding="utf-8", errors="ignore") as fh:
                    return {"output": fh.read()[:100000]}
            else:
                return {"output":"unsupported op"}
        finally:
            shutil.rmtree(work, ignore_errors=True)
