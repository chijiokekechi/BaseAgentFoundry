from agent.tools.base import BaseTool
from services.sandbox.local_runner import LocalSandboxRunner

class CodeExecTool(BaseTool):
    name = "code_exec"
    description = "Run code in a local sandbox (no network)."
    input_schema = {"type":"object","properties":{"lang":{"type":"string"},"code":{"type":"string"},"stdin":{"type":"string"}},"required":["lang","code"]}
    output_schema = {"type":"object","properties":{"stdout":{"type":"string"},"stderr":{"type":"string"},"exit_code":{"type":"integer"},"time_ms":{"type":"integer"}}}

    def __init__(self, timeout_s: int = 15, allow_network: bool = False):
        self.runner = LocalSandboxRunner(timeout_s=timeout_s, allow_network=allow_network)

    def run(self, lang: str, code: str, stdin: str|None=None, **kwargs) -> dict:
        res = self.runner.run(lang=lang, code=code, stdin=stdin or "")
        return {"stdout": res.stdout, "stderr": res.stderr, "exit_code": res.exit_code, "time_ms": res.time_ms}
