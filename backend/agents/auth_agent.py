import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_auth(architecture: dict) -> dict:
    """Generate authentication and authorization configuration."""
    prompt = f"""
You are a security architect.

Given the following app architecture, generate an auth configuration.

Return JSON only in this exact format:
{{
  "strategy": "jwt",
  "token_expiry": "7d",
  "roles": ["admin", "user"],
  "permissions": {{
    "admin": ["read", "write", "delete", "manage_users"],
    "user": ["read", "write_own"]
  }},
  "protected_routes": ["/dashboard", "/admin"],
  "public_routes": ["/login", "/register", "/"]
}}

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
