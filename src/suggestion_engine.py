"""
suggestion_engine.py
Combines ATS scoring feedback and JD match results into a single,
prioritized list of actionable resume suggestions.
"""

from typing import Dict, Any, List


class SuggestionEngine:
    """Generates prioritized, actionable suggestions for improving a resume."""

    WEAK_VERBS = ["responsible for", "helped with", "worked on", "involved in", "assisted in"]

    def generate(self, ats_result: Dict[str, Any], jd_result: Dict[str, Any] = None,
                 raw_text: str = "") -> List[Dict[str, str]]:
        suggestions: List[Dict[str, str]] = []

        for msg in ats_result.get("feedback", []):
            suggestions.append({"priority": "High", "category": "ATS Formatting", "suggestion": msg})

        if jd_result:
            missing = jd_result.get("missing_skills", [])
            if missing:
                shown = ", ".join(missing[:8])
                suggestions.append({
                    "priority": "High",
                    "category": "Job Description Match",
                    "suggestion": f"Add or highlight these JD keywords if you have the experience: {shown}."
                })
            if jd_result.get("overall_match_score", 0) < 50:
                suggestions.append({
                    "priority": "Medium",
                    "category": "Job Description Match",
                    "suggestion": "Overall match with this job description is low — tailor your summary and "
                                  "skills section to mirror the language used in the posting."
                })

        weak_verb_hits = [v for v in self.WEAK_VERBS if v in raw_text.lower()]
        if weak_verb_hits:
            suggestions.append({
                "priority": "Medium",
                "category": "Language & Impact",
                "suggestion": "Replace passive phrases like '" + weak_verb_hits[0] +
                              "' with strong action verbs (e.g., 'led', 'built', 'optimized', 'automated')."
            })

        if not any(char.isdigit() for char in raw_text):
            suggestions.append({
                "priority": "Medium",
                "category": "Language & Impact",
                "suggestion": "Add quantifiable results (%, numbers, time saved, revenue impact) to strengthen "
                              "your bullet points."
            })

        # De-duplicate and sort by priority
        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        seen = set()
        unique_suggestions = []
        for s in suggestions:
            key = s["suggestion"]
            if key not in seen:
                seen.add(key)
                unique_suggestions.append(s)
        unique_suggestions.sort(key=lambda s: priority_order.get(s["priority"], 3))

        return unique_suggestions
