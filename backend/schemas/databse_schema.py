from pydantic import BaseModel
from typing import List, Optional


class Field(BaseModel):
    name: str
    type: str
    nullable: Optional[bool] = True
    primary_key: Optional[bool] = False


class Relation(BaseModel):
    field: str
    references: str
    type: str


class Table(BaseModel):
    name: str
    fields: List[Field]
    relations: Optional[List[Relation]] = []


class DatabaseSchema(BaseModel):
    tables: List[Table]
