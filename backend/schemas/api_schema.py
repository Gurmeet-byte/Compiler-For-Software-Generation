from pydantic import BaseModel
from typing import List, Optional


class Endpoint(BaseModel):
    path: str
    method: str
    description: Optional[str] = ""
    auth_required: Optional[bool] = True
    roles: Optional[List[str]] = []


class APISchema(BaseModel):
    endpoints: List[Endpoint]
