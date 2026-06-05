"""
Ambiguity Analyzer: Detect conflicts and vague requirements.
"""


class AmbiguityAnalyzer:
    @staticmethod
    def analyze(prompt: str) -> dict:
        """
        Detect ambiguities, conflicts, and vague requirements in prompt.
        """
        report = {
            "ambiguity_score": 0.0,
            "conflicts": [],
            "missing_information": [],
            "recommendation": "",
            "is_ambiguous": False
        }

        if not prompt or len(prompt.strip()) < 10:
            report["ambiguity_score"] = 0.95
            report["missing_information"].append("Prompt is empty or too short")
            report["is_ambiguous"] = True
            report["recommendation"] = "Provide a more detailed description of what you want to build"
            return report

        prompt_lower = prompt.lower()
        score = 0.0

        # Check for contradictions
        contradictions = [
            ("cannot delete", "delete", "Conflicting delete permissions"),
            ("read-only", "modify", "Conflicting modification permissions"),
            ("no access", "full access", "Conflicting access levels"),
            ("users can", "users cannot", "Conflicting user capabilities"),
        ]

        for phrase1, phrase2, conflict_desc in contradictions:
            if phrase1 in prompt_lower and phrase2 in prompt_lower:
                report["conflicts"].append(conflict_desc)
                score += 0.2

        # Check for vague language
        vague_terms = ["stuff", "things", "whatever", "something", "anything", "some system", "make it"]
        vague_count = sum(1 for term in vague_terms if term in prompt_lower)
        score += vague_count * 0.15

        # Check for underspecified elements
        if "entity" not in prompt_lower and "table" not in prompt_lower and "object" not in prompt_lower:
            if "manage" in prompt_lower or "system" in prompt_lower:
                report["missing_information"].append("No clear entities/data structures mentioned")
                score += 0.1

        if "user" not in prompt_lower and "role" not in prompt_lower:
            report["missing_information"].append("User roles not specified")
            score += 0.1

        if "api" not in prompt_lower and "endpoint" not in prompt_lower and "interface" not in prompt_lower:
            report["missing_information"].append("API/interface requirements not specified")
            score += 0.05

        # Check for impossibly large scope
        words = prompt.split()
        if len(words) > 200:
            report["missing_information"].append("Prompt is very large - may be overspecified")
            score += 0.1

        # Check for nonsense/gibberish
        if all(len(word) < 3 or not any(c.isalpha() for c in word) for word in words[:5]):
            report["ambiguity_score"] = 0.99
            report["is_ambiguous"] = True
            report["conflicts"].append("Input appears to be gibberish or nonsensical")
            report["recommendation"] = "Please provide a valid description of your application"
            return report

        # Clamp score between 0 and 1
        report["ambiguity_score"] = min(max(score, 0.0), 1.0)
        report["is_ambiguous"] = report["ambiguity_score"] > 0.3

        # Generate recommendation
        if report["is_ambiguous"]:
            if report["conflicts"]:
                report["recommendation"] = "Resolve conflicting requirements before generation"
            elif report["missing_information"]:
                report["recommendation"] = "Add more details: " + ", ".join(report["missing_information"])
            else:
                report["recommendation"] = "Clarify ambiguous terms in your prompt"
        else:
            report["recommendation"] = "Prompt is clear and ready for compilation"

        return report
