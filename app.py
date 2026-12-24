"""
app.py
AI Resume Analyzer - Streamlit entry point.
"""

from __future__ import annotations

import html
import json
import logging
from pathlib import Path
from typing import Any, Iterable

import streamlit as st

from src.ats_scorer import ATSScorer
from src.auth import AuthManager
from src.database import DatabaseManager
from src.hr_interview_engine import HRInterviewEngine
from src.interview_engine import InterviewEngine
from src.jd_matcher import JDMatcher
from src.resume_parser import ResumeParser
from src.skill_extractor import SkillExtractor
from src.suggestion_engine import SuggestionEngine

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
SKILLS_PATH = BASE_DIR / "data" / "skills.json"
DB_PATH = BASE_DIR / "resume_analyzer.db"

APP_NAME = "Resume Analyzer"
HISTORY_LIMIT = 10
DEFAULT_THEME = "Classic Ivory"
PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}

logger = logging.getLogger(__name__)

st.set_page_config(
    page_title=f"{APP_NAME} | AI-Powered Resume Review",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Themes
# ----------------------------------------------------------------------------

THEMES: dict[str, dict[str, str]] = {
    "Classic Ivory": {
        "color-scheme": "light",
        "bg": "#f6f1e7",
        "surface": "#ffffff",
        "surface2": "#fbf8f1",
        "ink": "#1c2333",
        "muted": "#6b7280",
        "line": "#e3d9c4",
        "accent": "#b08d57",
        "primary": "#14213d",
        "on-primary": "#ffffff",
        "side-bg": "#14213d",
        "side-ink": "#f1ece0",
        "hero-a": "#14213d",
        "hero-b": "#2b4170",
        "hero-ink": "#faf7f0",
        "good": "#2f6b4f",
        "good-bg": "#eaf4ee",
        "bad": "#9b2c2c",
        "bad-bg": "#fbeeee",
        "warn": "#9a6a12",
        "warn-bg": "#fbf3e1",
        "shadow": "0 6px 22px rgba(20, 33, 61, 0.08)",
    },
    "Midnight Gold": {
        "color-scheme": "dark",
        "bg": "#0e1320",
        "surface": "#161d30",
        "surface2": "#1b2438",
        "ink": "#ebe8df",
        "muted": "#9aa3b5",
        "line": "#2a3550",
        "accent": "#d4b06a",
        "primary": "#d4b06a",
        "on-primary": "#0e1320",
        "side-bg": "#090d18",
        "side-ink": "#ebe8df",
        "hero-a": "#1b2438",
        "hero-b": "#26345a",
        "hero-ink": "#f5efe0",
        "good": "#6fcf97",
        "good-bg": "#14291f",
        "bad": "#ff8f8f",
        "bad-bg": "#341b1f",
        "warn": "#e8b04a",
        "warn-bg": "#2f2713",
        "shadow": "0 8px 26px rgba(0, 0, 0, 0.45)",
    },
    "Emerald Study": {
        "color-scheme": "light",
        "bg": "#f1f4ee",
        "surface": "#ffffff",
        "surface2": "#f7f9f4",
        "ink": "#16241d",
        "muted": "#5d6b63",
        "line": "#d9e0d3",
        "accent": "#b8923a",
        "primary": "#12493a",
        "on-primary": "#ffffff",
        "side-bg": "#0f3d31",
        "side-ink": "#eef3ea",
        "hero-a": "#12493a",
        "hero-b": "#237a60",
        "hero-ink": "#f4f8f1",
        "good": "#1f7a4d",
        "good-bg": "#e6f4ec",
        "bad": "#a33a3a",
        "bad-bg": "#fbeded",
        "warn": "#8f6510",
        "warn-bg": "#faf2dc",
        "shadow": "0 6px 22px rgba(18, 73, 58, 0.10)",
    },
}

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Inter:wght@400;500;600;700&family=Lora:ital,wght@0,500;1,400&display=swap');

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: var(--bg) !important;
    color: var(--ink);
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"], #MainMenu, footer { visibility: hidden; }
.block-container { max-width: 1180px; padding: 1.4rem 1.5rem 3rem; }

h1, h2, h3, h4 { font-family: 'Playfair Display', Georgia, serif !important; color: var(--ink) !important; }
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li { color: var(--ink); }
[data-testid="stCaptionContainer"] { color: var(--muted) !important; }
[data-testid="stWidgetLabel"] p, label p { color: var(--ink) !important; font-weight: 600; font-size: 0.88rem; }

.brand { display: flex; align-items: center; gap: 0.8rem; padding: 0.2rem 0 0.6rem; }
.brand-mark {
    width: 44px; height: 44px; border-radius: 12px; display: grid; place-items: center;
    background: linear-gradient(135deg, var(--hero-a), var(--hero-b)); color: var(--accent);
    font-size: 1.35rem; box-shadow: var(--shadow);
}
.brand-name { font-family: 'Playfair Display', Georgia, serif; font-size: 1.55rem; font-weight: 700; color: var(--ink); line-height: 1.1; }
.brand-name span { color: var(--accent); }
.brand-sub { font-size: 0.78rem; color: var(--muted); letter-spacing: 0.04em; }
.top-rule { height: 1px; background: linear-gradient(90deg, var(--accent), var(--line) 40%, transparent); margin: 0 0 1.4rem; }

.hero {
    background: linear-gradient(135deg, var(--hero-a), var(--hero-b));
    border-radius: 18px; padding: 2.1rem 2.2rem; color: var(--hero-ink);
    box-shadow: var(--shadow); position: relative; overflow: hidden;
}
.hero::after {
    content: ""; position: absolute; right: -60px; top: -60px; width: 220px; height: 220px;
    border-radius: 50%; background: radial-gradient(circle, rgba(255,255,255,0.14), transparent 70%);
}
.hero-eyebrow { font-size: 0.72rem; letter-spacing: 0.18em; text-transform: uppercase; color: var(--accent); font-weight: 700; }
.hero-title { font-family: 'Playfair Display', Georgia, serif; font-size: 2.15rem; font-weight: 700; line-height: 1.18; margin: 0.5rem 0 0.7rem; color: var(--hero-ink); }
.hero-sub { font-family: 'Lora', Georgia, serif; font-style: italic; opacity: 0.88; color: var(--hero-ink); line-height: 1.55; }
.feat { display: flex; gap: 0.7rem; align-items: flex-start; margin-top: 0.85rem; color: var(--hero-ink); font-size: 0.93rem; }
.feat i { color: var(--accent); font-style: normal; margin-top: 1px; }
.feat b { color: var(--hero-ink); }
.feat span { opacity: 0.8; }

.hero.compact { padding: 1.5rem 1.8rem; }
.hero.compact .hero-title { font-size: 1.7rem; margin-bottom: 0.3rem; }

.steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.9rem; margin: 1.1rem 0 1.4rem; }
.step {
    background: var(--surface); border: 1px solid var(--line); border-radius: 14px;
    padding: 0.95rem 1.1rem; display: flex; gap: 0.8rem; align-items: center; box-shadow: var(--shadow);
}
.step-num {
    min-width: 34px; height: 34px; border-radius: 50%; display: grid; place-items: center;
    background: var(--surface2); border: 1px solid var(--accent); color: var(--accent);
    font-family: 'Playfair Display', serif; font-weight: 700;
}
.step-t { font-weight: 600; color: var(--ink); font-size: 0.92rem; }
.step-d { color: var(--muted); font-size: 0.8rem; }

.section-title {
    font-family: 'Playfair Display', Georgia, serif; font-size: 1.35rem; font-weight: 700; color: var(--ink);
    margin: 0.4rem 0 0.9rem; display: flex; align-items: center; gap: 0.6rem;
}
.section-title::before { content: ""; width: 5px; height: 1.2em; border-radius: 3px; background: var(--accent); }
.section-title small { font-family: 'Inter', sans-serif; font-size: 0.8rem; font-weight: 500; color: var(--muted); }

.card {
    background: var(--surface); border: 1px solid var(--line); border-radius: 16px;
    padding: 1.2rem 1.3rem; box-shadow: var(--shadow); height: 100%;
}
.card-label { font-size: 0.7rem; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); margin-bottom: 0.7rem; }

.gauge { display: flex; align-items: center; gap: 1.2rem; }
.ring {
    --p: 0; width: 118px; height: 118px; min-width: 118px; border-radius: 50%;
    background: conic-gradient(var(--accent) calc(var(--p) * 1%), var(--line) 0);
    display: grid; place-items: center;
}
.ring-inner { width: 90px; height: 90px; border-radius: 50%; background: var(--surface); display: grid; place-items: center; text-align: center; }
.ring-num { font-family: 'Playfair Display', serif; font-size: 1.85rem; font-weight: 700; color: var(--ink); line-height: 1; }
.ring-max { font-size: 0.7rem; color: var(--muted); }
.pill { display: inline-block; font-size: 0.72rem; font-weight: 700; padding: 0.2rem 0.7rem; border-radius: 999px; letter-spacing: 0.03em; }
.pill.good { background: var(--good-bg); color: var(--good); }
.pill.warn { background: var(--warn-bg); color: var(--warn); }
.pill.bad  { background: var(--bad-bg);  color: var(--bad); }
.gauge-note { color: var(--muted); font-size: 0.82rem; margin-top: 0.55rem; line-height: 1.45; }

.hint { display: flex; flex-direction: column; justify-content: center; height: 100%; color: var(--muted); font-size: 0.88rem; line-height: 1.5; }
.hint b { color: var(--ink); font-family: 'Playfair Display', serif; font-size: 1.05rem; }

.stats { display: grid; grid-template-columns: 1fr 1fr; gap: 0.7rem; }
.stat { background: var(--surface2); border: 1px solid var(--line); border-radius: 12px; padding: 0.65rem 0.85rem; }
.stat-n { font-family: 'Playfair Display', serif; font-size: 1.5rem; font-weight: 700; color: var(--ink); line-height: 1.1; }
.stat-l { font-size: 0.72rem; color: var(--muted); }

.group-label { font-weight: 600; font-size: 0.88rem; color: var(--ink); margin: 0.3rem 0 0.4rem; }
.chip-row { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-bottom: 1.1rem; }
.chip { font-size: 0.8rem; font-weight: 500; padding: 0.28rem 0.75rem; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); }
.chip.matched { background: var(--good-bg); border-color: transparent; color: var(--good); }
.chip.missing { background: var(--bad-bg);  border-color: transparent; color: var(--bad); }
.chip.empty { border-style: dashed; color: var(--muted); background: transparent; }

.row-item { display: flex; justify-content: space-between; align-items: center; padding: 0.75rem 0.3rem; border-bottom: 1px solid var(--line); }
.row-item .k { color: var(--ink); }
.row-item .v { font-weight: 700; color: var(--ink); background: var(--surface2); border: 1px solid var(--line); border-radius: 8px; padding: 0.1rem 0.65rem; }

.notice { background: var(--warn-bg); color: var(--warn); border-radius: 12px; padding: 0.85rem 1.1rem; margin-top: 1rem; font-size: 0.9rem; line-height: 1.55; }
.notice b { display: block; margin-bottom: 0.2rem; }

.suggestion { background: var(--surface); border: 1px solid var(--line); border-left: 5px solid var(--muted); border-radius: 12px; padding: 0.9rem 1.15rem; margin-bottom: 0.75rem; box-shadow: var(--shadow); }
.suggestion.high { border-left-color: var(--bad); }
.suggestion.medium { border-left-color: var(--warn); }
.suggestion.low { border-left-color: var(--good); }
.suggestion .meta { display: flex; gap: 0.5rem; align-items: center; margin-bottom: 0.4rem; font-size: 0.72rem; color: var(--muted); letter-spacing: 0.06em; text-transform: uppercase; font-weight: 600; }
.suggestion .body { color: var(--ink); line-height: 1.55; font-size: 0.94rem; }

[data-testid="stSidebar"] { background: var(--side-bg); border-right: 1px solid rgba(255, 255, 255, 0.06); }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--side-ink); }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: var(--accent) !important; font-size: 1.1rem !important; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: var(--side-ink) !important; opacity: 0.7; }
[data-testid="stSidebar"] hr { border-color: rgba(255, 255, 255, 0.14); }
.user-card { display: flex; gap: 0.75rem; align-items: center; padding: 0.4rem 0 0.9rem; }
.avatar { width: 42px; height: 42px; border-radius: 50%; display: grid; place-items: center; background: var(--accent); color: #14213d; font-weight: 700; font-family: 'Playfair Display', serif; font-size: 1.1rem; }
.user-name { font-weight: 600; color: var(--side-ink); }
.user-role { font-size: 0.74rem; opacity: 0.65; color: var(--side-ink); }
.history-item { border-left: 2px solid var(--accent); padding: 0.1rem 0 0.1rem 0.75rem; margin-bottom: 0.5rem; line-height: 1.4; }
.history-item .name { font-size: 0.88rem; font-weight: 600; color: var(--side-ink); word-break: break-all; }
.history-item .scores { font-size: 0.76rem; color: var(--side-ink); opacity: 0.85; }
.history-item .time { font-size: 0.7rem; color: var(--side-ink); opacity: 0.55; }

button[data-testid^="stBaseButton"], .stButton > button, .stFormSubmitButton > button {
    background: var(--surface); color: var(--ink); border: 1px solid var(--line);
    border-radius: 10px; font-weight: 600; letter-spacing: 0.02em; transition: all 0.15s ease;
}
button[data-testid^="stBaseButton"] p, .stButton > button p, .stFormSubmitButton > button p { color: inherit !important; }
button[data-testid^="stBaseButton"]:hover, .stButton > button:hover { border-color: var(--accent); transform: translateY(-1px); box-shadow: var(--shadow); }
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"],
button[kind="primary"], button[kind="primaryFormSubmit"] {
    background: var(--primary); color: var(--on-primary); border-color: var(--primary);
}
button[data-testid="stBaseButton-primary"]:hover, button[data-testid="stBaseButton-primaryFormSubmit"]:hover { filter: brightness(1.12); }
button:disabled { opacity: 0.45 !important; transform: none !important; box-shadow: none !important; }
[data-testid="stSidebar"] button[data-testid^="stBaseButton"], [data-testid="stSidebar"] .stButton > button {
    background: transparent; color: var(--side-ink); border: 1px solid var(--accent);
    padding: 0.1rem 0.45rem !important;
    min-height: 1.75rem !important;
    font-size: 0.85rem !important;
    border-radius: 8px !important;
}

.stTabs [data-baseweb="tab-list"] { gap: 0.3rem; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] { padding: 0.65rem 1.05rem; background: transparent; }
.stTabs [data-baseweb="tab"] p { color: var(--muted) !important; font-weight: 600; }
.stTabs [data-baseweb="tab"][aria-selected="true"] p { color: var(--ink) !important; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--accent); height: 3px; }
.stTabs [data-baseweb="tab-border"] { background: var(--line); }

[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface); border: 1px solid var(--line) !important; border-radius: 16px; box-shadow: var(--shadow);
}
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"] { background: var(--surface2) !important; border-radius: 10px !important; }
.stTextInput input, .stTextArea textarea { color: var(--ink) !important; background: transparent !important; caret-color: var(--accent); }
.stTextInput input::placeholder, .stTextArea textarea::placeholder { color: var(--muted); opacity: 0.8; }
[data-baseweb="input"], [data-baseweb="textarea"] { border: 1px solid var(--line) !important; }
[data-baseweb="select"] > div { background: var(--surface) !important; border: 1px solid var(--line) !important; border-radius: 10px !important; }
[data-baseweb="select"] * { color: var(--ink) !important; }
[data-baseweb="select"] svg { fill: var(--muted) !important; }
[data-baseweb="popover"] [role="listbox"], [data-baseweb="popover"] ul { background: var(--surface) !important; }
[data-baseweb="popover"] li { color: var(--ink) !important; background: var(--surface) !important; }
[data-baseweb="popover"] li:hover { background: var(--surface2) !important; }

[data-testid="stFileUploaderDropzone"] { background: var(--surface2); border: 2px dashed var(--accent); border-radius: 14px; }
[data-testid="stFileUploaderDropzone"] * { color: var(--muted) !important; }
[data-testid="stFileUploaderDropzone"] button { background: var(--surface) !important; border: 1px solid var(--line) !important; }
[data-testid="stFileUploaderDropzone"] button * { color: var(--ink) !important; }
[data-testid="stFileUploaderFile"] *, [data-testid="stFileUploaderFileName"] { color: var(--ink) !important; }
.stSpinner, .stSpinner * { color: var(--ink) !important; }
[data-testid="stAlert"] { border-radius: 12px; }

.app-footer { margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--line); text-align: center; font-size: 0.76rem; color: var(--muted); letter-spacing: 0.05em; }

@media (max-width: 760px) {
    .steps { grid-template-columns: 1fr; }
    .gauge { flex-direction: column; align-items: flex-start; }
    .hero-title { font-size: 1.7rem; }
}
"""


def current_theme_name() -> str:
    name = st.session_state.get("theme", DEFAULT_THEME)
    return name if name in THEMES else DEFAULT_THEME


def inject_theme() -> None:
    tokens = THEMES[current_theme_name()]
    variables = ":root{" + "".join(f"--{key}:{value};" for key, value in tokens.items()) + "}"
    st.markdown(f"<style>{variables}\n{BASE_CSS}</style>", unsafe_allow_html=True)


def _on_theme_change() -> None:
    st.session_state.theme = st.session_state["theme_picker"]


@st.cache_resource
def get_services() -> dict[str, Any]:
    db = DatabaseManager(str(DB_PATH))
    skill_extractor = SkillExtractor(str(SKILLS_PATH))
    return {
        "db": db,
        "auth": AuthManager(db),
        "parser": ResumeParser(),
        "skill_extractor": skill_extractor,
        "scorer": ATSScorer(),
        "matcher": JDMatcher(skill_extractor),
        "suggester": SuggestionEngine(),
        "interviewer": InterviewEngine(),
        "hr_interviewer": HRInterviewEngine(),
    }


def init_session_state() -> None:
    defaults = {"logged_in": False, "user": None, "analysis": None, "theme": DEFAULT_THEME}
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def logout() -> None:
    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.analysis = None


def esc(value: Any) -> str:
    return html.escape(str(value))


def md(markup: str) -> None:
    flat = "".join(line.strip() for line in markup.strip().splitlines())
    st.markdown(flat, unsafe_allow_html=True)


def section_title(text: str, note: str = "") -> None:
    extra = f" <small>{esc(note)}</small>" if note else ""
    md(f'<div class="section-title">{esc(text)}{extra}</div>')


def render_top_bar() -> None:
    left, right = st.columns([5, 1.5], vertical_alignment="center")
    with left:
        md(
            f"""
            <div class="brand">
                <div class="brand-mark">&#9830;</div>
                <div>
                    <div class="brand-name">AI <span>Resume</span> Analyzer</div>
                    <div class="brand-sub">ATS scoring &middot; Job matching &middot; Smart suggestions</div>
                </div>
            </div>
            """
        )
    with right:
        names = list(THEMES)
        st.selectbox(
            "Theme",
            names,
            index=names.index(current_theme_name()),
            key="theme_picker",
            on_change=_on_theme_change,
            label_visibility="collapsed",
        )
    md('<div class="top-rule"></div>')


def grade_for(pct: float) -> tuple[str, str, str]:
    if pct >= 80:
        return "Excellent", "good", "Strong result. Only minor polishing is needed."
    if pct >= 60:
        return "Good", "good", "Solid foundation with room to sharpen a few areas."
    if pct >= 40:
        return "Fair", "warn", "Noticeable gaps. Follow the recommendations below."
    return "Needs improvement", "bad", "Significant changes are recommended."


def render_gauge_card(label: str, score: float, max_score: float = 100) -> None:
    pct = min(max(score / max_score, 0), 1) * 100 if max_score else 0
    grade, tone, note = grade_for(pct)
    md(
        f"""
        <div class="card">
            <div class="card-label">{esc(label)}</div>
            <div class="gauge">
                <div class="ring" style="--p:{pct:.1f}">
                    <div class="ring-inner">
                        <div><div class="ring-num">{score:.0f}</div><div class="ring-max">/ {max_score:.0f}</div></div>
                    </div>
                </div>
                <div>
                    <span class="pill {tone}">{esc(grade)}</span>
                    <div class="gauge-note">{esc(note)}</div>
                </div>
            </div>
        </div>
        """
    )


def render_hint_card() -> None:
    md(
        """
        <div class="card">
            <div class="card-label">Job description match</div>
            <div class="hint">
                <b>Not analysed yet</b>
                Paste a job description above and run the analysis again to see how well your resume fits the role.
            </div>
        </div>
        """
    )


def render_stats_card(stats: list[tuple[Any, str]]) -> None:
    tiles = "".join(
        f'<div class="stat"><div class="stat-n">{esc(n)}</div><div class="stat-l">{esc(label)}</div></div>'
        for n, label in stats
    )
    md(f'<div class="card"><div class="card-label">Snapshot</div><div class="stats">{tiles}</div></div>')


def render_chips(items: Iterable[str], variant: str = "", empty_text: str = "None detected") -> None:
    items = list(items or [])
    if not items:
        md(f'<div class="chip-row"><span class="chip empty">{esc(empty_text)}</span></div>')
        return
    chips = "".join(f'<span class="chip {variant}">{esc(i)}</span>' for i in items)
    md(f'<div class="chip-row">{chips}</div>')


def render_key_value_rows(rows: dict[str, Any]) -> None:
    body = "".join(
        f'<div class="row-item"><span class="k">{esc(str(k).replace("_", " ").title())}</span>'
        f'<span class="v">{esc(v)}</span></div>'
        for k, v in rows.items()
    )
    md(body)


def render_suggestion(suggestion: dict[str, Any]) -> None:
    priority = str(suggestion.get("priority", "Low"))
    tone = priority.lower() if priority.lower() in PRIORITY_ORDER else "low"
    pill_tone = {"high": "bad", "medium": "warn", "low": "good"}[tone]
    md(
        f"""
        <div class="suggestion {tone}">
            <div class="meta"><span class="pill {pill_tone}">{esc(priority)}</span>{esc(suggestion.get("category", "General"))}</div>
            <div class="body">{esc(suggestion.get("suggestion", ""))}</div>
        </div>
        """
    )


def render_auth_page(auth: AuthManager) -> None:
    render_top_bar()
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        md(
            """
            <div class="hero">
                <div class="hero-eyebrow">AI-powered resume review</div>
                <div class="hero-title">Make every line of your resume count.</div>
                <div class="hero-sub">Know exactly how recruiters and applicant tracking systems read your resume, then fix what matters.</div>
                <div class="feat"><i>&#9670;</i><div><b>ATS compatibility score</b><br><span>See how well your resume survives automated screening.</span></div></div>
                <div class="feat"><i>&#9670;</i><div><b>Job description matching</b><br><span>Compare against a real role and spot missing skills.</span></div></div>
                <div class="feat"><i>&#9670;</i><div><b>Prioritised suggestions</b><br><span>Clear, ranked actions you can apply right away.</span></div></div>
            </div>
            """
        )
    with right:
        section_title("Member access")
        tab_login, tab_register = st.tabs(["Sign in", "Create account"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
            if submitted:
                if not username.strip() or not password:
                    st.error("Please enter both username and password.")
                else:
                    success, message, user = auth.login(username, password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error(message)

        with tab_register:
            with st.form("register_form"):
                new_username = st.text_input("Choose a username")
                new_email = st.text_input("Email address")
                new_password = st.text_input("Choose a password", type="password")
                submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
            if submitted:
                if not new_username.strip() or not new_email.strip() or not new_password:
                    st.error("All fields are required.")
                else:
                    success, message = auth.register(new_username, new_email, new_password)
                    (st.success if success else st.error)(message)


def render_sidebar(services: dict[str, Any]) -> None:
    user = st.session_state.user
    username = str(user["username"])
    with st.sidebar:
        md(
            f"""
            <div class="user-card">
                <div class="avatar">{esc(username[:1].upper())}</div>
                <div><div class="user-name">{esc(username)}</div><div class="user-role">Signed in</div></div>
            </div>
            """
        )
        st.button("Sign out", use_container_width=True, on_click=logout)

        st.divider()
        st.subheader("Recent analyses")
        history = services["db"].get_history_for_user(user["id"])
        if not history:
            st.caption("No analyses yet.")

        for record in history[:HISTORY_LIMIT]:
            when = str(record["created_at"])[:16].replace("T", " ")
            jd_score = record["jd_match_score"] if record["jd_match_score"] is not None else "-"

            col_item, col_del = st.columns([0.82, 0.18], vertical_alignment="center")
            with col_item:
                md(
                    f"""
                    <div class="history-item">
                        <div class="name">{esc(record["resume_filename"])}</div>
                        <div class="scores">ATS {esc(record["ats_score"])} &middot; JD {esc(jd_score)}</div>
                        <div class="time">{esc(when)}</div>
                    </div>
                    """
                )
            with col_del:
                if st.button("🗑️", key=f"delete_{record['id']}", help="Delete this analysis"):
                    services["db"].delete_analysis(record["id"], user["id"])
                    st.rerun()


def run_analysis(services: dict[str, Any], resume_file, jd_text: str) -> dict[str, Any]:
    parsed_resume = services["parser"].parse(resume_file)
    raw_text = parsed_resume["raw_text"]
    extracted_skills = services["skill_extractor"].extract_skills(raw_text)
    ats_result = services["scorer"].score(parsed_resume, extracted_skills)
    jd_result = None
    if jd_text and jd_text.strip():
        jd_result = services["matcher"].match(raw_text, jd_text)
    suggestions = services["suggester"].generate(ats_result, jd_result, raw_text)
    return {
        "parsed_resume": parsed_resume,
        "extracted_skills": extracted_skills,
        "ats_result": ats_result,
        "jd_result": jd_result,
        "suggestions": suggestions,
        "filename": resume_file.name,
    }


def persist_analysis(services: dict[str, Any], result: dict[str, Any]) -> None:
    jd_result = result["jd_result"]
    services["db"].save_analysis(
        user_id=st.session_state.user["id"],
        resume_filename=result["filename"],
        ats_score=result["ats_result"]["total_score"],
        jd_match_score=jd_result["overall_match_score"] if jd_result else None,
        extracted_skills=json.dumps(result["extracted_skills"]),
        missing_skills=json.dumps(jd_result["missing_skills"] if jd_result else []),
    )


def render_results(analysis: dict[str, Any], services: dict[str, Any]) -> None:
    ats_result = analysis["ats_result"]
    jd_result = analysis["jd_result"]
    skills = analysis["extracted_skills"]
    suggestions = sorted(
        analysis["suggestions"] or [],
        key=lambda s: PRIORITY_ORDER.get(str(s.get("priority", "low")).lower(), 3),
    )
    high_count = sum(1 for s in suggestions if str(s.get("priority", "")).lower() == "high")

    section_title("Analysis report", analysis["filename"])

    col_ats, col_jd, col_stats = st.columns([1.15, 1.15, 1], gap="medium")
    with col_ats:
        render_gauge_card("ATS compatibility", ats_result["total_score"])
    with col_jd:
        if jd_result:
            render_gauge_card("Job description match", jd_result["overall_match_score"])
        else:
            render_hint_card()
    with col_stats:
        render_stats_card(
            [
                (len(skills.get("technical", [])), "Technical skills"),
                (len(skills.get("soft", [])), "Soft skills"),
                (len(suggestions), "Recommendations"),
                (high_count, "High priority"),
            ]
        )

    st.write("")
    tab_breakdown, tab_skills, tab_jd, tab_suggestions, tab_interview, tab_hr = st.tabs(
        ["ATS Breakdown", "Skills Inventory", "Job Match", "Recommendations", "Technical Round", "AI HR Interview"]
    )

    with tab_breakdown:
        render_key_value_rows(ats_result["breakdown"])
        feedback = ats_result.get("feedback")
        if feedback:
            items = "<br>".join(f"&bull; {esc(f)}" for f in feedback)
            md(f'<div class="notice"><b>Points to review</b>{items}</div>')

    with tab_skills:
        md('<div class="group-label">Technical skills</div>')
        render_chips(skills.get("technical", []))
        md('<div class="group-label">Soft skills</div>')
        render_chips(skills.get("soft", []))

    with tab_jd:
        if jd_result:
            render_key_value_rows(
                {
                    "Text similarity": f"{jd_result['text_similarity']}%",
                    "Skill overlap": f"{jd_result['skill_match_percentage']}%",
                }
            )
            md('<div class="group-label" style="margin-top:1rem">Matched skills</div>')
            render_chips(jd_result["matched_skills"], "matched", "No matches")
            md('<div class="group-label">Missing skills</div>')
            render_chips(jd_result["missing_skills"], "missing", "No gaps found")
        else:
            st.caption("Paste a job description above and run the analysis again to see match details.")

    with tab_suggestions:
        if suggestions:
            for suggestion in suggestions:
                render_suggestion(suggestion)
        else:
            st.caption("No recommendations. Your resume looks solid.")

    # ---------------- TECHNICAL ROUND (CODE ONLY: DSA + SQL) ----------------
    with tab_interview:
        st.markdown("#### Technical Round - Code Questions (DSA + SQL)")
        st.caption("Only code-based questions: predict the output of DSA and SQL snippets.")

        from src.interview_engine import InterviewEngine
        engine = InterviewEngine()

        sets = engine.build_sets()

        if not sets:
            st.info("No code questions available.")
        else:
            set_names = [s["name"] for s in sets]
            chosen_set_name = st.selectbox("Choose a set", set_names, key="code_set_selector")
            chosen_set = next(s for s in sets if s["name"] == chosen_set_name)
            questions = chosen_set["questions"]

            st.markdown(f"**{chosen_set_name}** &middot; {len(questions)} code questions")
            st.write("")

            with st.form(key=f"code_form_{chosen_set_name}"):
                answers: dict[str, int] = {}
                for idx, q in enumerate(questions, 1):
                    st.markdown(f"**Q{idx}. [{q['skill']} - Code Output]**")
                    st.markdown(q["question"])
                    choice = st.radio(
                        "Choose your answer:",
                        options=list(range(len(q["options"]))),
                        format_func=lambda i, opts=q["options"]: opts[i],
                        index=None,
                        key=f"code_{chosen_set_name}_{q['id']}",
                        label_visibility="collapsed",
                    )
                    answers[q["id"]] = choice
                    st.write("")

                submitted = st.form_submit_button("Submit answers", type="primary", use_container_width=True)

            if submitted:
                total = len(questions)
                correct = 0
                for q in questions:
                    if answers.get(q["id"]) == q["answer"]:
                        correct += 1
                score_pct = (correct / total) * 100 if total else 0
                st.success(f"Score: **{correct} / {total}** ({score_pct:.0f}%)")

                st.markdown("#### Review")
                for idx, q in enumerate(questions, 1):
                    user_choice = answers.get(q["id"])
                    is_correct = user_choice == q["answer"]
                    badge = "✅" if is_correct else "❌"
                    correct_opt = q["options"][q["answer"]]
                    user_opt = q["options"][user_choice] if user_choice is not None else "Not answered"
                    st.markdown(f"**{badge} Q{idx}. {q['skill']}**")
                    st.markdown(q["question"])
                    st.caption(f"Your answer: {user_opt}  |  Correct answer: {correct_opt}")
                    st.write("")

    # ---------------- AI HR INTERVIEW (VOICE BASED - WORKING) ----------------
    with tab_hr:
        import streamlit.components.v1 as components

        st.markdown("#### AI HR Interview (Voice Based)")
        st.caption("AI HR will speak the question, and you can answer using your voice or by typing.")

        # AI HR photo
        col_avatar, col_info = st.columns([0.25, 0.75], vertical_alignment="center")
        with col_avatar:
            st.markdown(
                """
                <div style="display:flex; justify-content:center;">
                    <img src="https://cdn-icons-png.flaticon.com/512/4140/4140048.png"
                         style="width:120px; height:120px; border-radius:50%;
                                border:4px solid var(--accent); box-shadow:var(--shadow);" />
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_info:
            st.markdown("**AI HR Manager**")
            st.caption("I will speak each question. Use the mic to answer or type below.")

        st.divider()

        if "hr_index" not in st.session_state:
            st.session_state.hr_index = 0
        if "hr_results" not in st.session_state:
            st.session_state.hr_results = []
        if "hr_started" not in st.session_state:
            st.session_state.hr_started = False

        hr_engine = services["hr_interviewer"]
        hr_questions = hr_engine.get_questions(skills.get("technical", []))

        if not st.session_state.hr_started:
            if st.button("🎤 Start AI HR Interview", type="primary"):
                st.session_state.hr_started = True
                st.session_state.hr_index = 0
                st.session_state.hr_results = []
                st.rerun()
        else:
            idx = st.session_state.hr_index
            if idx < len(hr_questions):
                q = hr_questions[idx]
                st.markdown(f"**Question {idx + 1} of {len(hr_questions)}**")
                st.info(q["question"])

                # -------- VOICE: Text-to-Speech (AI HR bolta hai) --------
                tts_html = f"""
                <div style="text-align:center; margin: 8px 0;">
                    <button onclick="speakQuestion()"
                            style="padding:10px 20px;border-radius:10px;border:1px solid #d4b06a;
                                   background:#161d30;color:#d4b06a;font-weight:600;cursor:pointer;">
                        🔊 Play Question (AI HR Voice)
                    </button>
                </div>
                <script>
                    function speakQuestion() {{
                        const synth = window.speechSynthesis;
                        synth.cancel();
                        const utter = new SpeechSynthesisUtterance({q['question']!r});
                        utter.lang = 'en-US';
                        utter.rate = 0.95;
                        synth.speak(utter);
                    }}
                    // Auto-speak on load (may be blocked by browser; button always works)
                    setTimeout(speakQuestion, 400);
                </script>
                """
                components.html(tts_html, height=70)

                # -------- VOICE: Speech-to-Text (User bolta hai) --------
                stt_html = """
                <div style="text-align:center; margin: 6px 0;">
                    <button id="micBtn" onclick="startListening()"
                            style="padding:10px 20px;border-radius:10px;border:1px solid #d4b06a;
                                   background:#161d30;color:#d4b06a;font-weight:600;cursor:pointer;">
                        🎙️ Start Speaking
                    </button>
                    <div id="status" style="color:#d4b06a;font-size:0.85rem;margin-top:6px;"></div>
                    <textarea id="transcript" placeholder="Your spoken answer will appear here..."
                              style="width:100%;height:80px;margin-top:6px;border-radius:10px;
                                     border:1px solid #2a3550;background:#1b2438;color:#ebe8df;padding:8px;"></textarea>
                </div>
                <script>
                    let recognition = null;
                    function startListening() {
                        const status = document.getElementById('status');
                        const transcriptBox = document.getElementById('transcript');
                        const micBtn = document.getElementById('micBtn');

                        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
                            status.textContent = "❌ Speech recognition not supported in this browser. Use Chrome/Edge.";
                            return;
                        }
                        recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
                        recognition.lang = 'en-US';
                        recognition.interimResults = true;
                        recognition.continuous = false;

                        recognition.onstart = () => {
                            micBtn.textContent = "🔴 Listening...";
                            status.textContent = "Speak now...";
                        };
                        recognition.onresult = (event) => {
                            let finalText = '';
                            for (let i = event.resultIndex; i < event.results.length; i++) {
                                finalText += event.results[i][0].transcript;
                            }
                            transcriptBox.value = finalText;
                        };
                        recognition.onerror = (e) => {
                            status.textContent = "Error: " + e.error;
                            micBtn.textContent = "🎙️ Start Speaking";
                        };
                        recognition.onend = () => {
                            micBtn.textContent = "🎙️ Start Speaking";
                            status.textContent = "✅ Done. Copy your answer below and submit.";
                        };
                        recognition.start();
                    }
                </script>
                """
                components.html(stt_html, height=230)

                st.caption("👉 Copy the transcript from above box and paste it below (or type directly), then submit.")

                with st.form(key=f"hr_form_{q['id']}"):
                    answer = st.text_area(
                        "Your answer (paste spoken text or type):",
                        height=120,
                        key=f"hr_answer_{q['id']}",
                    )
                    submitted = st.form_submit_button("Submit answer", type="primary", use_container_width=True)

                if submitted:
                    evaluation = hr_engine.evaluate_answer(q, answer)
                    st.session_state.hr_results.append({
                        "question": q["question"],
                        "answer": answer,
                        "score": evaluation["score"],
                        "feedback": evaluation["feedback"],
                        "matched_keywords": evaluation.get("matched_keywords", []),
                        "wrong_points": evaluation.get("wrong_points", []),
                        "ideal": evaluation.get("ideal", ""),
                    })
                    st.session_state.hr_index += 1
                    st.rerun()

            else:
                # -------- FINAL RATING --------
                st.success("🎉 AI HR Interview completed!")

                rating = hr_engine.final_rating(st.session_state.hr_results)
                avg = rating["average"]
                stars = rating["stars"]
                good = rating["good"]
                bad = rating["bad"]
                total_q = rating["total_questions"]

                st.markdown("### Overall Rating")
                star_str = "⭐" * stars + "☆" * (5 - stars)
                st.markdown(f"<div style='font-size:2.2rem'>{star_str}</div>", unsafe_allow_html=True)
                st.metric("Average Score", f"{avg}/100")
                st.metric("Good Answers", f"{good}/{total_q}")
                st.metric("Wrong / Weak Answers", f"{bad}/{total_q}")

                st.write("---")
                st.markdown("#### Detailed Review")
                for i, res in enumerate(st.session_state.hr_results, 1):
                    st.markdown(f"**Q{i}. {res['question']}**")
                    st.markdown(f"*Your answer:* {res['answer']}")
                    st.markdown(f"*Score:* **{res['score']}/100**")
                    st.markdown(f"*Feedback:* {res['feedback']}")
                    if res.get("matched_keywords"):
                        st.caption(f"Matched keywords: {', '.join(res['matched_keywords'])}")
                    if res.get("wrong_points"):
                        st.caption(f"Missing points: {', '.join(res['wrong_points'])}")
                    if res.get("ideal"):
                        st.caption(f"Ideal answer hint: {res['ideal']}")
                    st.write("---")

                if st.button("Restart Interview", type="primary"):
                    st.session_state.hr_started = False
                    st.session_state.hr_index = 0
                    st.session_state.hr_results = []
                    st.rerun()

    st.write("")
    st.caption("PDF report export is temporarily unavailable.")


def render_dashboard(services: dict[str, Any]) -> None:
    render_top_bar()
    render_sidebar(services)

    username = esc(st.session_state.user["username"])
    md(
        f"""
        <div class="hero compact">
            <div class="hero-eyebrow">Dashboard</div>
            <div class="hero-title">Welcome back, {username}.</div>
            <div class="hero-sub">Upload a resume, optionally add a job description, and receive a structured review.</div>
        </div>
        <div class="steps">
            <div class="step"><div class="step-num">1</div><div><div class="step-t">Upload resume</div><div class="step-d">Text-based PDF file</div></div></div>
            <div class="step"><div class="step-num">2</div><div><div class="step-t">Add a job description</div><div class="step-d">Optional, enables matching</div></div></div>
            <div class="step"><div class="step-num">3</div><div><div class="step-t">Review results</div><div class="step-d">Scores and recommendations</div></div></div>
        </div>
        """
    )

    section_title("Submit for review")
    with st.container(border=True):
        col_upload, col_jd = st.columns(2, gap="large")
        with col_upload:
            resume_file = st.file_uploader("Resume (PDF)", type=["pdf"])
        with col_jd:
            jd_text = st.text_area(
                "Job description (optional)",
                height=150,
                placeholder="Paste the target job description to enable skill matching...",
            )
        analyze_clicked = st.button(
            "Analyze resume", type="primary", disabled=resume_file is None, use_container_width=True
        )

    if analyze_clicked and resume_file is not None:
        try:
            with st.spinner("Reviewing your resume..."):
                result = run_analysis(services, resume_file, jd_text)
                st.session_state.analysis = result
                persist_analysis(services, result)
        except Exception:
            logger.exception("Resume analysis failed")
            st.session_state.analysis = None
            st.error(
                "We could not analyze this file. Please make sure it is a valid, "
                "text-based PDF (not a scanned image) and try again."
            )

    analysis = st.session_state.analysis
    if not analysis:
        st.write("")
        st.info("Upload a PDF resume and select **Analyze resume** to begin.")
        return

    st.write("")
    render_results(analysis, services)


def render_footer() -> None:
    md(f'<div class="app-footer">{esc(APP_NAME)} &middot; Built with Streamlit</div>')


def main() -> None:
    init_session_state()
    services = get_services()
    inject_theme()

    if st.session_state.logged_in:
        render_dashboard(services)
    else:
        render_auth_page(services["auth"])

    render_footer()


if __name__ == "__main__":
    main()