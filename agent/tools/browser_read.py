from typing import Dict, Any
import requests
from bs4 import BeautifulSoup
from readability import Document
from agent.tools.base import BaseTool

class BrowserReadError(Exception): pass

class BrowserReadTool(BaseTool):
    name = "browser_read"
    description = "Fetch and parse a web page; returns cleaned text."
    input_schema = {"type":"object","properties":{"url":{"type":"string"}},"required":["url"]}
    output_schema = {"type":"object","properties":{"content":{"type":"string"},"title":{"type":"string"}}}

    def run(self, url: str, **kwargs) -> dict:
        r = requests.get(url, timeout=15)
        if r.status_code >= 400:
            raise BrowserReadError(f"HTTP {r.status_code}")
        doc = Document(r.text)
        title = doc.short_title()
        html = doc.summary()
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(separator="\n")
        return {"title": title, "content": text[:10000]}
