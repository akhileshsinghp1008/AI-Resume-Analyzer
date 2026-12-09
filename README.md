# AI Resume Analyzer

A Streamlit web app that parses a PDF resume, scores its ATS (Applicant
Tracking System) friendliness, extracts skills, matches it against a job
description, and generates actionable suggestions — with a downloadable
PDF report and per-user login/history.

## Features

- **Authentication** — register/login with salted password hashing, stored in SQLite.
- **Resume upload & PDF parsing** — extracts raw text, contact info, and section headers via `pdfplumber`.
- **ATS score** — rule-based score out of 100 across 5 weighted categories (contact info, sections, length, formatting, skills density).
- **Skill extraction** — matches resume text against a curated technical/soft-skills taxonomy.
- **JD matching** — TF-IDF cosine similarity + skill-overlap percentage against a pasted job description.
- **Resume suggestions** — prioritized, actionable feedback combining ATS gaps, missing JD keywords, and language/impact tips.
- **Download report** — one-click PDF export of the full analysis via `fpdf2`.
- **History** — every analysis is saved per-user and shown in the sidebar.

## Tech stack

Python · Streamlit · SQLite · pdfplumber (PDF parsing) · scikit-learn (TF-IDF/NLP) · fpdf2 (PDF report) · OOP architecture · Git

## Project structure

```
resume_analyzer/
├── app.py                    # Streamlit UI + orchestration
├── requirements.txt
├── data/
│   └── skills.json           # Skills taxonomy used for extraction & matching
├── src/
│   ├── database.py           # DatabaseManager — SQLite (users, analysis_history)
│   ├── auth.py                # AuthManager — register/login, password hashing
│   ├── resume_parser.py       # ResumeParser — PDF text + structure extraction
│   ├── skill_extractor.py     # SkillExtractor — phrase-matching NLP
│   ├── ats_scorer.py          # ATSScorer — weighted rule-based scoring
│   ├── jd_matcher.py          # JDMatcher — TF-IDF + skill overlap
│   ├── suggestion_engine.py   # SuggestionEngine — prioritized advice
│   └── report_generator.py    # ReportGenerator — PDF report builder
└── .streamlit/config.toml     # Theme
```

Each module is a self-contained class (`DatabaseManager`, `AuthManager`,
`ResumeParser`, `SkillExtractor`, `ATSScorer`, `JDMatcher`,
`SuggestionEngine`, `ReportGenerator`) wired together in `app.py` —
straightforward OOP composition, no framework magic.

## Setup

```bash
# 1. Clone / unzip the project, then cd into it
cd resume_analyzer

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`. On first run it creates
`resume_analyzer.db` automatically (SQLite, no setup needed).

## Usage

1. **Create an account** on the "Create account" tab, then log in.
2. **Upload a PDF resume.**
3. *(Optional)* Paste a job description to get a match score.
4. Click **Analyze Resume**.
5. Review the ATS score breakdown, extracted skills, JD match detail, and suggestions across the tabs.
6. Click **Download Full Report (PDF)** to save a summary.
7. Past analyses appear in the sidebar for quick reference.

## Notes / possible extensions

- Skill taxonomy (`data/skills.json`) is easy to extend — add more terms under `technical`/`soft`/`sections`.
- Password hashing uses salted SHA-256 to avoid an extra native dependency (`bcrypt`); swap in `bcrypt` or `passlib` for production use.
- JD matching currently blends TF-IDF cosine similarity (40%) with skill overlap (60%) — tune the weights in `JDMatcher.match()` if desired.
- To support `.docx` resumes, add a parser branch using `python-docx` alongside `ResumeParser`.
