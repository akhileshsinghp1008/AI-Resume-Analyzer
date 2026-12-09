"""
resume_parser.py
Extracts raw text, contact details, and section presence from an uploaded PDF resume.
"""

import re
from typing import Dict, List, Any, BinaryIO

import pdfplumber


class ResumeParser:
    """Parses a PDF resume into raw text and structured information."""

    SECTION_HEADERS = [
        "education", "experience", "work experience", "professional experience",
        "skills", "projects", "certifications", "achievements", "summary",
        "objective", "internship", "publications", "awards"
    ]

    EMAIL_PATTERN = r"[\w\.-]+@[\w\.-]+\.\w+"
    PHONE_PATTERN = r"(?:\+?\d{1,3}[\s-]?)?\d{10}|\+?\d{1,3}[\s-]?\d{3}[\s-]?\d{3}[\s-]?\d{4}"
    LINKEDIN_PATTERN = r"(?:linkedin\.com/in/[\w-]+)"
    GITHUB_PATTERN = r"(?:github\.com/[\w-]+)"

    def parse(self, file_obj: BinaryIO) -> Dict[str, Any]:
        """Parse the given PDF file-like object and return structured resume data."""
        raw_text = self._extract_text(file_obj)
        return {
            "raw_text": raw_text,
            "word_count": len(raw_text.split()),
            "contact_info": self._extract_contact_info(raw_text),
            "sections_found": self._detect_sections(raw_text),
            "bullet_point_count": self._count_bullets(raw_text),
        }

    def _extract_text(self, file_obj: BinaryIO) -> str:
        text_chunks: List[str] = []
        with pdfplumber.open(file_obj) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_chunks.append(page_text)
        return "\n".join(text_chunks)

    def _extract_contact_info(self, text: str) -> Dict[str, Any]:
        email_match = re.search(self.EMAIL_PATTERN, text)
        phone_match = re.search(self.PHONE_PATTERN, text)
        linkedin_match = re.search(self.LINKEDIN_PATTERN, text, re.IGNORECASE)
        github_match = re.search(self.GITHUB_PATTERN, text, re.IGNORECASE)
        return {
            "email": email_match.group(0) if email_match else None,
            "phone": phone_match.group(0) if phone_match else None,
            "linkedin": linkedin_match.group(0) if linkedin_match else None,
            "github": github_match.group(0) if github_match else None,
        }

    def _detect_sections(self, text: str) -> Dict[str, bool]:
        lower_text = text.lower()
        return {
            header: bool(re.search(r"\b" + re.escape(header) + r"\b", lower_text))
            for header in self.SECTION_HEADERS
        }

    def _count_bullets(self, text: str) -> int:
        bullet_markers = ["•", "●", "▪", "-", "*"]
        count = 0
        for line in text.splitlines():
            stripped = line.strip()
            if stripped and stripped[0] in bullet_markers:
                count += 1
        return count
