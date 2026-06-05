import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_api(architecture: dict, schema: dict) -> dict:
    """Generate REST API endpoints for all entities."""
    prompt = f"""
You are a backend API designer.

Given the following app architecture and database schema, generate a complete REST API definition.

Return JSON only in this exact format:
{{
  "endpoints": [
    {{
      "path": "/api/entity",
      "method": "GET|POST|PUT|DELETE",
      "description": "What this endpoint does",
      "auth_required": true,
      "roles": ["admin", "user"],
      "request_body": {{}},
      "response": {{}}
    }}
  ]
}}

Generate full CRUD endpoints for each entity. Include auth endpoints:
POST /api/auth/register, POST /api/auth/login, POST /api/auth/logout.

Architecture:
{json.dumps(architecture, indent=2)}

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
