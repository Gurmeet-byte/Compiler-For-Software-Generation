
from pydantic import BaseModel
from typing import List

class Page(BaseModel):
    name:str
    components:list[str]

class UISchema(BaseModel):
    pages:list[Page]