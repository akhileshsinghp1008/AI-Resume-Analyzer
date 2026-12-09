"""
report_generator.py
Builds a downloadable PDF report summarizing the ATS score, JD match,
extracted skills, and suggestions for a given resume analysis.
"""

from datetime import datetime
from typing import Dict, Any, List, Optional

from fpdf import FPDF


class ReportGenerator:
    """Generates a PDF report from analysis results."""

    def __init__(self):
        self.pdf = FPDF()
        self.pdf.set_auto_page_break(auto=True, margin=15)

    def clean_text(self, text: str) -> str:
        """Clean and format text for FPDF."""

        replacements = {
            "—": "-",
            "–": "-",
            "•": "-",
            "→": "->",
            "✓": "OK",
            "’": "'",
            "“": '"',
            "”": '"'
        }

        for old, new in replacements.items():
            text = text.replace(old, new)

        # Remove unsupported characters
        text = text.encode("latin-1", "ignore").decode("latin-1")

        # Break very long words/strings
        words = text.split(" ")
        fixed_words = []

        for word in words:
            if len(word) > 40:
                chunks = [
                    word[i:i + 40]
                    for i in range(0, len(word), 40)
                ]
                fixed_words.extend(chunks)
            else:
                fixed_words.append(word)

        return " ".join(fixed_words)

    def safe_cell(self, pdf, text: str, height=7):
        """Safely write text into PDF cells."""
        pdf.multi_cell(
            0,
            height,
            self.clean_text(str(text))
        )

    def build(
        self,
        filename: str,
        ats_result: Dict[str, Any],
        extracted_skills: Dict[str, List[str]],
        jd_result: Optional[Dict[str, Any]],
        suggestions: List[Dict[str, str]]
    ) -> bytes:

        pdf = self.pdf

        pdf.add_page()

        self._add_title(
            pdf,
            "AI Resume Analyzer - Report"
        )

        pdf.set_font(
            "Helvetica",
            "",
            10
        )

        self.safe_cell(
            pdf,
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )

        self.safe_cell(
            pdf,
            f"Source file: {filename}"
        )

        pdf.ln(4)

        # ATS Score Section

        self._add_section_header(
            pdf,
            f"ATS Score: {ats_result['total_score']} / 100"
        )

        for category, value in ats_result["breakdown"].items():

            self.safe_cell(
                pdf,
                f"- {category.replace('_', ' ').title()}: {value}"
            )

        pdf.ln(2)


        # JD Match Section

        if jd_result:

            self._add_section_header(
                pdf,
                f"Job Description Match: {jd_result['overall_match_score']}%"
            )

            self.safe_cell(
                pdf,
                f"- Text similarity: {jd_result['text_similarity']}%"
            )

            self.safe_cell(
                pdf,
                f"- Skill overlap: {jd_result['skill_match_percentage']}%"
            )


            if jd_result.get("missing_skills"):

                self.safe_cell(
                    pdf,
                    "- Missing skills: "
                    + ", ".join(jd_result["missing_skills"])
                )

            pdf.ln(2)


        # Extracted Skills Section

        self._add_section_header(
            pdf,
            "Extracted Skills"
        )

        technical = ", ".join(
            extracted_skills.get("technical", [])
        )

        soft = ", ".join(
            extracted_skills.get("soft", [])
        )


        self.safe_cell(
            pdf,
            "Technical: " + (
                technical
                if technical
                else "None detected"
            )
        )


        self.safe_cell(
            pdf,
            "Soft Skills: " + (
                soft
                if soft
                else "None detected"
            )
        )

        pdf.ln(2)


        # Suggestions Section

        self._add_section_header(
            pdf,
            "Suggestions"
        )


        for suggestion in suggestions:

            suggestion_text = (
                f"[{suggestion.get('priority','')}] "
                f"{suggestion.get('category','')}: "
                f"{suggestion.get('suggestion','')}"
            )

            self.safe_cell(
                pdf,
                suggestion_text
            )


        return bytes(pdf.output())


    def _add_title(
        self,
        pdf: FPDF,
        text: str
    ) -> None:

        pdf.set_font(
            "Helvetica",
            "B",
            16
        )

        self.safe_cell(
            pdf,
            text,
            height=12
        )


    def _add_section_header(
        self,
        pdf: FPDF,
        text: str
    ) -> None:

        pdf.set_font(
            "Helvetica",
            "B",
            12
        )

        pdf.set_text_color(
            30,
            60,
            114
        )

        self.safe_cell(
            pdf,
            text,
            height=9
        )

        pdf.set_text_color(
            0,
            0,
            0
        )
