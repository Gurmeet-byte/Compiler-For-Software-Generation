import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_database_code(schema: dict) -> dict:
    """Generate SQLAlchemy ORM models and Alembic migration from schema."""
    prompt = f"""
You are a Python backend developer expert in SQLAlchemy.

Given the following database schema, generate:
1. SQLAlchemy ORM model classes (using declarative base)
2. A simple SQL migration script (CREATE TABLE statements)

Return JSON only in this exact format:
{{
  "models_code": "# Python SQLAlchemy models code here as a string",
  "migration_sql": "-- SQL migration here as a string",
  "requirements": ["sqlalchemy", "alembic"]
}}

Use SQLAlchemy 2.x style. Include proper relationships, foreign keys, and indexes.
Always include a User model with email, hashed_password, role fields.

Schema:
{json.dumps(schema, indent=2)}
"""

    def _call():
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            ),
        )
        return json.loads(response.text)

    return call_with_retry(_call)
