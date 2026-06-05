
from pydantic import BaseModel
from typing import List
class Role(BaseModel):
    name:str
    permissions:list[str]

class AuthSchema(BaseModel):
    roles:list[Role]