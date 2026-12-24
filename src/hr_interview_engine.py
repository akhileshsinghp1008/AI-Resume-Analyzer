"""
hr_interview_engine.py
AI HR Interview engine with voice support & rating.
"""

from typing import List, Dict, Any
import re


HR_QUESTIONS: List[Dict[str, Any]] = [
    {
        "id": "hr1",
        "question": "Tell me about yourself and your background.",
        "keywords": ["experience", "skills", "project", "education", "worked", "background"],
        "ideal": "Summarize your experience, key skills, notable projects and education.",
    },
    {
        "id": "hr2",
        "question": "What are your strongest technical skills and how have you used them?",
        "keywords": ["python", "java", "sql", "project", "used", "built", "developed", "skills"],
        "ideal": "Mention your top skills and give a concrete example of how you applied them.",
    },
    {
        "id": "hr3",
        "question": "Describe a challenging project you worked on. What was your role?",
        "keywords": ["project", "role", "challenge", "solution", "team", "result", "problem"],
        "ideal": "Use the STAR method: Situation, Task, Action, Result.",
    },
    {
        "id": "hr4",
        "question": "How do you handle tight deadlines or pressure?",
        "keywords": ["prioritize", "plan", "time", "manage", "deadline", "focus", "pressure"],
        "ideal": "Talk about prioritization, planning and staying calm under pressure.",
    },
    {
        "id": "hr5",
        "question": "Why do you want to work in this role or company?",
        "keywords": ["role", "company", "interest", "growth", "match", "skills", "opportunity"],
        "ideal": "Connect your skills and goals with the role and company.",
    },
    {
        "id": "hr6",
        "question": "Tell me about a time you worked in a team and faced a conflict.",
        "keywords": ["team", "conflict", "communication", "resolve", "listen", "solution"],
        "ideal": "Show communication and conflict-resolution skills.",
    },
    {
        "id": "hr7",
        "question": "Where do you see yourself in 3 to 5 years?",
        "keywords": ["growth", "learn", "lead", "career", "goal", "future"],
        "ideal": "Show ambition, learning mindset and alignment with the role.",
    },
    {
        "id": "hr8",
        "question": "What is your biggest strength and weakness?",
        "keywords": ["strength", "weakness", "improve", "learn", "focus", "honest"],
        "ideal": "Be honest, and show how you are improving your weakness.",
    },
]


class HRInterviewEngine:
    """Generates HR questions and evaluates user answers with rating."""

    def get_questions(self, skills: List[str] | None = None) -> List[Dict[str, Any]]:
        return list(HR_QUESTIONS)

    def evaluate_answer(self, question: Dict[str, Any], answer: str) -> Dict[str, Any]:
        if not answer or not answer.strip():
            return {
                "score": 0,
                "feedback": "You did not answer the question. Please provide a response.",
                "matched_keywords": [],
                "wrong_points": ["No answer provided"],
                "ideal": question.get("ideal", ""),
            }

        text = answer.lower()
        words = re.findall(r"\b\w+\b", text)
        matched = [kw for kw in question["keywords"] if kw in words or kw in text]
        missing = [kw for kw in question["keywords"] if kw not in matched]

        total_kw = max(len(question["keywords"]), 1)
        kw_score = (len(matched) / total_kw) * 70
        length_score = min(len(words) / 40, 1.0) * 30
        score = int(min(round(kw_score + length_score), 100))

        if score >= 75:
            feedback = "Excellent answer! You covered key points well."
        elif score >= 50:
            feedback = "Good answer. Try to add more specific examples and details."
        elif score >= 25:
            feedback = "Fair answer. Include more relevant keywords and elaborate."
        else:
            feedback = "Weak answer. Please provide a more detailed and relevant response."

        return {
            "score": score,
            "feedback": feedback,
            "matched_keywords": matched,
            "wrong_points": missing,
            "ideal": question.get("ideal", ""),
        }

    def final_rating(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Return overall rating with stars, percentage and good/bad breakdown."""
        if not results:
            return {"average": 0, "stars": 0, "total_questions": 0, "good": 0, "bad": 0}

        total = sum(r["score"] for r in results)
        avg = total / len(results)
        stars = round(avg / 20)  # 0-5 stars
        good = sum(1 for r in results if r["score"] >= 50)
        bad = len(results) - good
        return {
            "average": round(avg, 1),
            "stars": stars,
            "total_questions": len(results),
            "good": good,
            "bad": bad,
        }