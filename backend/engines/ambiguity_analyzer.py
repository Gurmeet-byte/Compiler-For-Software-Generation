"""
AmbiguityAnalyzer: Detect vague, conflicting, or underspecified requirements.
"""
import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


class AmbiguityAnalyzer:
    def analyze(self, prompt: str, intent: dict) -> dict:
        """
        Analyze prompt for ambiguities, conflicts, and missing information.
        Returns: { ambiguity_score, conflicts, missing_information, recommendation }
        """
        
        analysis_prompt = f"""
You are an expert requirements analyst specializing in detecting ambiguity and conflicts.

Analyze this user prompt and extracted intent for:
1. Vague or unclear requirements
2. Conflicting requirements (contradictions)
3. Underspecified features (missing critical details)

User Prompt:
"{prompt}"

Extracted Intent:
{json.dumps(intent, indent=2)}

Return JSON only:
{{
  "ambiguity_score": 0.0-1.0,
  "clarity": "clear|moderate|vague|very_vague",
  "conflicts": [
    {{
      "conflict": "Description of the contradiction",
      "severity": "high|medium|low",
      "example": "Specific text showing the conflict"
    }}
  ],
  "missing_information": [
    {{
      "category": "Authentication|Data Model|Business Rules|UI|etc",
      "missing": "What information is missing",
      "impact": "high|medium|low",
      "suggestion": "Recommended clarification question"
    }}
  ],
  "vague_requirements": [
    {{
      "requirement": "The vague requirement text",
      "issue": "Why it's vague",
      "clarification_needed": "What should be clarified"
    }}
  ],
  "recommendation": "Overall recommendation: proceed|clarify|redesign"
}}

Examples of conflicts:
- "Users can delete records but cannot delete records"
- "Admin-only feature but all users have access"
- "Required field but nullable"

Score guidelines:
- 0.0-0.2: Very clear, minimal ambiguity
- 0.3-0.5: Some vagueness but workable
- 0.6-0.8: Significant ambiguity
- 0.9-1.0: Extremely vague or conflicting
"""

        def _call():
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=analysis_prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json"),
            )
            return json.loads(response.text)

        try:
            return call_with_retry(_call)
        except Exception as e:
            return {
                "ambiguity_score": 0.5,
                "clarity": "unknown",
                "conflicts": [],
                "missing_information": [],
                "vague_requirements": [],
                "recommendation": "proceed",
                "error": str(e)
            }
