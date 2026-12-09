"""
ats_scorer.py

Improved ATS scoring engine for AI Resume Analyzer.
Produces more realistic ATS scores and actionable feedback.
"""

from typing import Dict, Any, List


class ATSScorer:

    CORE_SECTIONS = [
        "education",
        "experience",
        "skills",
        "projects"
    ]

    WEIGHTS = {
        "contact_info": 15,
        "sections": 25,
        "length": 15,
        "formatting": 15,
        "skills_density": 20,
        "resume_quality": 10,
    }

    def score(
        self,
        parsed_resume: Dict[str, Any],
        extracted_skills: Dict[str, List[str]]
    ):

        breakdown = {}
        feedback = []

        breakdown["contact_info"], fb = self._score_contact(
            parsed_resume["contact_info"]
        )
        feedback.extend(fb)

        breakdown["sections"], fb = self._score_sections(
            parsed_resume["sections_found"]
        )
        feedback.extend(fb)

        breakdown["length"], fb = self._score_length(
            parsed_resume["word_count"]
        )
        feedback.extend(fb)

        breakdown["formatting"], fb = self._score_formatting(
            parsed_resume["bullet_point_count"]
        )
        feedback.extend(fb)

        breakdown["skills_density"], fb = self._score_skills(
            extracted_skills
        )
        feedback.extend(fb)

        breakdown["resume_quality"], fb = self._score_quality(
            parsed_resume,
            extracted_skills
        )
        feedback.extend(fb)

        total = round(sum(breakdown.values()), 1)

        # Prevent unrealistic perfect scores
        if total > 95:
            total = 95

        return {
            "total_score": total,
            "breakdown": breakdown,
            "feedback": feedback,
        }

    def _score_contact(self, contact):

        score = 0
        feedback = []

        if contact.get("email"):
            score += 5
        else:
            feedback.append("Add a professional email address.")

        if contact.get("phone"):
            score += 5
        else:
            feedback.append("Add a phone number.")

        if contact.get("linkedin"):
            score += 5
        else:
            feedback.append("Add your LinkedIn profile.")

        return score, feedback

    def _score_sections(self, sections):

        score = 0
        feedback = []

        for sec in self.CORE_SECTIONS:
            found = False

            for key, value in sections.items():
                if value and (sec in key.lower() or key.lower() in sec):
                    found = True
                    break

            if found:
                score += 6
            else:
                feedback.append(
                    f"Missing '{sec.title()}' section."
                )

        score = min(score, 25)

        return score, feedback

    def _score_length(self, words):

        feedback = []

        if 400 <= words <= 800:
            return 15, feedback

        elif 300 <= words < 400:
            feedback.append(
                "Resume could include more quantified achievements."
            )
            return 12, feedback

        elif 800 < words <= 1000:
            feedback.append(
                "Resume is slightly lengthy."
            )
            return 11, feedback

        elif words < 300:
            feedback.append(
                "Resume is too short."
            )
            return 8, feedback

        else:
            feedback.append(
                "Resume is too long."
            )
            return 6, feedback

    def _score_formatting(self, bullets):

        feedback = []

        if bullets >= 12:
            return 15, feedback

        elif bullets >= 8:
            return 13, feedback

        elif bullets >= 5:
            feedback.append(
                "Use more bullet points to improve readability."
            )
            return 10, feedback

        elif bullets >= 2:
            feedback.append(
                "Formatting can be improved with additional bullet points."
            )
            return 7, feedback

        else:
            feedback.append(
                "Resume formatting is weak."
            )
            return 4, feedback

    def _score_skills(self, extracted):

        technical = len(extracted.get("technical", []))
        soft = len(extracted.get("soft", []))

        total = technical + soft

        feedback = []

        if total >= 18:
            score = 20

        elif total >= 14:
            score = 18

        elif total >= 10:
            score = 15

        elif total >= 7:
            score = 12
            feedback.append(
                "Add more relevant technical keywords."
            )

        elif total >= 4:
            score = 8
            feedback.append(
                "Expand your technical skills section."
            )

        else:
            score = 4
            feedback.append(
                "Very few technical skills detected."
            )

        return score, feedback

    def _score_quality(
        self,
        parsed_resume,
        extracted
    ):

        feedback = []

        score = 0

        words = parsed_resume["word_count"]
        bullets = parsed_resume["bullet_point_count"]
        skills = len(extracted.get("technical", []))

        if words >= 450:
            score += 3

        if bullets >= 8:
            score += 3

        if skills >= 10:
            score += 4

        if score < 6:
            feedback.append(
                "Add more measurable achievements and project details."
            )

        return score, feedback
