import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


def _slim_api_spec(api_spec: dict) -> dict:
    """Strip heavy request/response body details — UI agent only needs paths and methods."""
    endpoints = api_spec.get("endpoints", [])
    slim = [
        {
            "path": ep.get("path"),
            "method": ep.get("method"),
            "description": ep.get("description", ""),
            "auth_required": ep.get("auth_required", True),
        }
        for ep in endpoints
    ]
    return {"endpoints": slim}


def generate_ui(architecture: dict, api_spec: dict, auth_config: dict) -> dict:
    """Generate React component code for each page in the architecture."""
    prompt = f"""
You are an expert React developer.

Given the following app architecture, API spec, and auth config, generate React component code for each page.

Return JSON only in this exact format:
{{
  "components": [
    {{
      "name": "PageName",
      "filename": "PageName.jsx",
      "type": "page",
      "code": "import React from 'react';\\n\\nexport default function PageName() {{\\n  return <div>PageName</div>;\\n}}"
    }}
  ],
  "app_router": "// App.jsx router code here",
  "dependencies": ["react-router-dom", "axios", "tailwindcss"]
}}

Requirements:
- Use React functional components with hooks
- Use Tailwind CSS for styling
- Use axios for API calls
- Use react-router-dom for routing
- Generate a Login page, Register page, and all pages from architecture
- Each page should be complete and functional with real UI
- Include forms, tables, buttons as appropriate per page type
- Dashboard page should show summary stats

Architecture:
{json.dumps(architecture, indent=2)}

API Spec (paths only):
{json.dumps(_slim_api_spec(api_spec), indent=2)}

Auth Config:
{json.dumps(auth_config, indent=2)}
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
