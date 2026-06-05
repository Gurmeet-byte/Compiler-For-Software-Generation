"""
AssumptionEngine: Generate and document assumptions for vague/incomplete prompts.
"""
import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from utils.retry import call_with_retry

client = genai.Client(api_key=GEMINI_API_KEY)


class AssumptionEngine:
    def analyze_and_generate_assumptions(self, prompt: str, intent: dict) -> dict:
        """
        Analyze prompt for vagueness and generate assumptions.
        Returns: { assumptions: [...], confidence_score: 0-1 }
        """
        
        analysis_prompt = f"""
You are an expert requirements analyst.

Given this user prompt and extracted intent, identify what assumptions must be made due to vagueness or incompleteness.

User Prompt:
"{prompt}"

Extracted Intent:
{json.dumps(intent, indent=2)}

Generate a list of assumptions that were made to proceed with generation.

Common assumption categories:
- Authentication (Is auth required? What strategy?)
- Authorization (What roles exist? Default permissions?)
- Data relationships (How entities relate to each other)
- Business rules (Default behaviors, validation rules)
- UI preferences (Layout, styling, interactions)
- Deployment (Database type, hosting assumptions)

Return JSON only:
{{
  "assumptions": [
    {{
      "category": "Authentication|Authorization|Data|Business Rules|UI|Deployment",
      "assumption": "Clear statement of what was assumed",
      "confidence": "high|medium|low",
      "rationale": "Why this assumption was made"
    }}
  ],
  "confidence_score": 0.0-1.0,
  "completeness": "complete|partial|vague"
}}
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
                "assumptions": [{
                    "category": "Error",
                    "assumption": f"Failed to analyze assumptions: {str(e)}",
                    "confidence": "low",
                    "rationale": "Error during analysis"
                }],
                "confidence_score": 0.5,
                "completeness": "unknown"
            }
