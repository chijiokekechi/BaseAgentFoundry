from typing import List
from urllib.parse import urlparse

class Guardrails:
    def __init__(self, allow_domains: List[str], blocked_domains: List[str]):
        self.allow = set([d.strip().lower() for d in allow_domains if d])
        self.block = set([d.strip().lower() for d in blocked_domains if d])

    def domain_allowed(self, url: str) -> bool:
        hostname = urlparse(url).hostname or ""
        hostname = hostname.lower()
        if any(hostname.endswith(b) for b in self.block):
            return False
        if not self.allow:
            return True
        return any(hostname.endswith(a) for a in self.allow)
