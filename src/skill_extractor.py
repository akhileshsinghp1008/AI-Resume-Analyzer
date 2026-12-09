"""
skill_extractor.py
Extracts technical and soft skills from resume/JD text using normalized
phrase matching against a curated skills taxonomy (data/skills.json).

This avoids a heavyweight spaCy model download, keeping the app lightweight
and installable offline, while still doing real multi-word phrase matching
rather than naive substring search.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Set


class SkillExtractor:
    """Extracts known technical and soft skills from free text."""

    def __init__(self, skills_path: str = "data/skills.json"):
        path = Path(skills_path)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.technical_skills: List[str] = data["technical"]
        self.soft_skills: List[str] = data["soft"]
        self.all_skills: List[str] = self.technical_skills + self.soft_skills

    @staticmethod
    def _normalize(text: str) -> str:
        text = text.lower()
        text = re.sub(r"[^a-z0-9\+\#\.\s/]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Return the technical and soft skills found in the given text."""
        normalized = self._normalize(text)
        found_technical: Set[str] = set()
        found_soft: Set[str] = set()

        for skill in self.technical_skills:
            if self._contains_phrase(normalized, skill):
                found_technical.add(skill)
        for skill in self.soft_skills:
            if self._contains_phrase(normalized, skill):
                found_soft.add(skill)

        return {
            "technical": sorted(found_technical),
            "soft": sorted(found_soft),
        }

    @staticmethod
    def _contains_phrase(normalized_text: str, phrase: str) -> bool:
        pattern = r"\b" + re.escape(phrase.lower()) + r"\b"
        return re.search(pattern, normalized_text) is not None

    def find_missing_skills(self, resume_text: str, jd_text: str) -> List[str]:
        """Skills present in the JD but not detected in the resume."""
        resume_skills = self.extract_skills(resume_text)
        jd_skills = self.extract_skills(jd_text)

        resume_all = set(resume_skills["technical"]) | set(resume_skills["soft"])
        jd_all = set(jd_skills["technical"]) | set(jd_skills["soft"])

        return sorted(jd_all - resume_all)
