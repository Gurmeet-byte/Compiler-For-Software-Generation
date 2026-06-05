from schemas.app_schema import Architecture
from schemas.api_schema import APISchema
from schemas.databse_schema import DatabaseSchema


def validate_architecture(data: dict) -> dict:
    try:
        arch = Architecture(**data)
        return {"valid": True, "data": arch.model_dump()}
    except Exception as e:
        return {"valid": False, "error": str(e)}


def validate_api_schema(data: dict) -> dict:
    try:
        api = APISchema(**data)
        return {"valid": True, "data": api.model_dump()}
    except Exception as e:
        return {"valid": False, "error": str(e)}


def validate_database_schema(data: dict) -> dict:
    try:
        db = DatabaseSchema(**data)
        return {"valid": True, "data": db.model_dump()}
    except Exception as e:
        return {"valid": False, "error": str(e)}
