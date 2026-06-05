import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_schema(architecture: dict) -> dict:
    """Generate a full database schema with fields and relations from architecture."""
    prompt = f"""
You are a database architect.

Given the following application architecture, generate a full database schema.

Return JSON only in this exact format:
{{
  "tables": [
    {{
      "name": "TableName",
      "fields": [
        {{"name": "id", "type": "Integer", "primary_key": true}},
        {{"name": "field_name", "type": "String|Integer|Boolean|DateTime|Text|Float", "nullable": true}}
      ],
      "relations": [
        {{"field": "user_id", "references": "User.id", "type": "many-to-one"}}
      ]
    }}
  ]
}}

Always include an `id` primary key and `created_at` DateTime field for each table.
Add a `users` table if roles are present.

Architecture:
{json.dumps(architecture, indent=2)}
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
