from fastapi import Header
from typing import Optional
import uuid

def get_request_id(x_request_id: Optional[str] = Header(default=None)):
    return x_request_id or str(uuid.uuid4())
