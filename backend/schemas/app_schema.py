from pydantic import BaseModel
from typing import List, Optional


class Architecture(BaseModel):
    pages: List[str]
    entities: List[str]
    roles: List[str]


class GenerateRequest(BaseModel):
    prompt: str


class GenerateResponse(BaseModel):
    model_config = {"protected_namespaces": ()}

    project_id: str
    app_name: str
    intent: dict
    architecture: dict
    db_schema: dict
    api: dict
    auth: dict
    database_code: dict
    ui: dict
