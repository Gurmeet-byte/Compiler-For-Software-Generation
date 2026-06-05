import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


def extract_intent(prompt: str) -> dict:
    """Extract structured app requirements from a natural language prompt."""
    system = (
        "You are an expert software analyst. "
        "Extract structured app requirements from the user prompt. "
        "Return JSON only with keys: app_name, description, features (list), "
        "entities (list of entity names), roles (list of user roles), "
        "pages (list of page names)."
    )
    contents = f"{system}\n\nPrompt:\n{prompt}"

    def _call():
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )
        return json.loads(response.text)

    try:
        return call_with_retry(_call)
    except Exception as e:
        print(f"IntentAgent error: {e}")
        return {"error": str(e)}
