import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_architecture(intent: dict) -> dict:
    """Generate app architecture (pages, entities, roles) from extracted intent."""
    prompt = f"""
You are a software architect.

Convert the following intent into a detailed application architecture.

Return JSON only in this exact format:
{{
  "pages": ["PageName", ...],
  "entities": ["EntityName", ...],
  "roles": ["admin", "user", ...]
}}

Intent:
{json.dumps(intent, indent=2)}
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
