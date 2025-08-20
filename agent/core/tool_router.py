from agent.tools.web_search import WebSearchTool
from agent.tools.browser_read import BrowserReadTool
from agent.tools.code_exec import CodeExecTool
from agent.tools.git_tool import GitTool
from agent.tools.file_manager import FileManagerTool
from agent.memory.base import VectorStore
from agent.memory.embeddings import Embedder
from app.config import settings

class ToolRouter:
    def __init__(self, vec_store: VectorStore, embedder: Embedder):
        self.web_search = WebSearchTool(api_key=settings.bing_api_key)
        self.browser_read = BrowserReadTool()
        self.code_exec = CodeExecTool(timeout_s=settings.code_exec_timeout_s, allow_network=settings.code_exec_network)
        self.git = GitTool()
        self.file_manager = FileManagerTool()
        self.vec_store = vec_store
        self.embedder = embedder

    def list_tools(self):
        return ["web_search","browser_read","code_exec","git","file_manager"]

    def invoke(self, action: str, payload: dict) -> tuple[dict | None, Exception | None]:
        try:
            if action == "web_search":
                return self.web_search.run(**payload), None
            if action == "browser_read":
                return self.browser_read.run(**payload), None
            if action == "code_exec":
                return self.code_exec.run(**payload), None
            if action == "git":
                return self.git.run(**payload), None
            if action == "file_manager":
                return self.file_manager.run(**payload), None
            return None, ValueError(f"Unknown tool: {action}")
        except Exception as e:
            return None, e
