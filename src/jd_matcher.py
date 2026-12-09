"""
jd_matcher.py
Computes how well a resume matches a job description using TF-IDF vectorization
and cosine similarity, plus a skill-overlap-based match percentage.
"""

from typing import Dict, Any, List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.skill_extractor import SkillExtractor


class JDMatcher:
    """Matches a resume against a job description."""

    def __init__(self, skill_extractor: SkillExtractor):
        self.skill_extractor = skill_extractor

    def match(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        text_similarity = self._compute_text_similarity(resume_text, jd_text)
        skill_match = self._compute_skill_overlap(resume_text, jd_text)

        # Blend: skill overlap is a stronger, more interpretable signal than raw
        # TF-IDF similarity for short documents like resumes, so weight it higher.
        overall_score = round((0.4 * text_similarity) + (0.6 * skill_match["match_percentage"]), 1)

        return {
            "overall_match_score": overall_score,
            "text_similarity": text_similarity,
            "skill_match_percentage": skill_match["match_percentage"],
            "matched_skills": skill_match["matched_skills"],
            "missing_skills": skill_match["missing_skills"],
        }

    def _compute_text_similarity(self, resume_text: str, jd_text: str) -> float:
        if not resume_text.strip() or not jd_text.strip():
            return 0.0
        vectorizer = TfidfVectorizer(stop_words="english")
        try:
            tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
        except ValueError:
            return 0.0
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(float(similarity) * 100, 1)

    def _compute_skill_overlap(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        resume_skills = self.skill_extractor.extract_skills(resume_text)
        jd_skills = self.skill_extractor.extract_skills(jd_text)

        resume_all = set(resume_skills["technical"]) | set(resume_skills["soft"])
        jd_all = set(jd_skills["technical"]) | set(jd_skills["soft"])

        if not jd_all:
            return {"match_percentage": 0.0, "matched_skills": [], "missing_skills": []}

        matched = sorted(resume_all & jd_all)
        missing = sorted(jd_all - resume_all)
        match_percentage = round((len(matched) / len(jd_all)) * 100, 1)

        return {
            "match_percentage": match_percentage,
            "matched_skills": matched,
            "missing_skills": missing,
        }
