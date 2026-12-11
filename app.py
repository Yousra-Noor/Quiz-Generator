
import json
import os
import re
import textwrap
from typing import Any

import streamlit as st
from groq import Groq


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="QUIZFORM | AI Assessment Studio",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

MODEL_ID = "openai/gpt-oss-20b"
APP_NAME = "QUIZFORM"


# ============================================================
# PREMIUM INTERFACE STYLING
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --ink: #101828;
        --muted: #667085;
        --paper: #f4f6fb;
        --white: #ffffff;
        --line: #e5e9f2;
        --blue: #3659e3;
        --blue-dark: #2444c7;
        --navy: #111a33;
        --soft-blue: #edf1ff;
        --green: #16845b;
        --red: #c43d52;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        color: var(--ink);
    }

    .stApp {
        background:
            radial-gradient(ellipse at 78% 0%, rgba(91,119,235,.10), transparent 30%),
            linear-gradient(145deg, #f7f8fc 0%, #eef1f8 100%);
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    header[data-testid="stHeader"] {
        background: rgba(247,248,252,.82);
        backdrop-filter: blur(14px);
    }

    .block-container {
        max-width: 1260px;
        padding-top: 2.1rem;
        padding-bottom: 4rem;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111a33 0%, #18254a 100%);
        border-right: 1px solid rgba(255,255,255,.08);
    }

    [data-testid="stSidebar"] * {
        color: #eef2ff !important;
    }

    [data-testid="stSidebar"] .stCaption {
        color: #aeb9d8 !important;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,.14);
    }

    .brand-row {
        display: flex;
        align-items: center;
        gap: 11px;
        margin: 0 0 1.8rem 0;
    }

    .brand-mark {
        width: 38px;
        height: 38px;
        border-radius: 12px;
        background: linear-gradient(145deg,#7890ff,#3659e3 62%,#203bb3);
        box-shadow: 0 8px 18px rgba(54,89,227,.32),
        inset 0 1px 1px rgba(255,255,255,.55);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-family: Manrope,sans-serif;
        font-weight: 800;
        font-size: 17px;
    }

    .brand-name {
        color: #fff;
        font-family: Manrope,sans-serif;
        font-weight: 800;
        letter-spacing: 2.2px;
        font-size: 15px;
        line-height: 1.1;
    }

    .brand-sub {
        color: #aeb9d8;
        font-size: 10px;
        letter-spacing: 1.7px;
        margin-top: 4px;
    }

    .hero {
        position: relative;
        overflow: hidden;
        border-radius: 26px;
        padding: 36px 40px 34px;
        color: white;
        background:
            radial-gradient(circle at 84% 20%, rgba(138,160,255,.32), transparent 24%),
            radial-gradient(circle at 100% 100%, rgba(69,104,226,.40), transparent 32%),
            linear-gradient(125deg,#111a33 0%,#1a2a55 56%,#243d83 100%);
        box-shadow: 0 22px 48px rgba(22,35,78,.20),
        inset 0 1px 0 rgba(255,255,255,.14);
        border: 1px solid rgba(255,255,255,.10);
        margin-bottom: 25px;
    }

    .hero:after {
        content: "";
        position: absolute;
        width: 300px;
        height: 300px;
        right: -90px;
        top: -140px;
        border-radius: 50%;
        border: 1px solid rgba(255,255,255,.16);
        box-shadow: 0 0 0 28px rgba(255,255,255,.025),
        0 0 0 58px rgba(255,255,255,.02);
    }

    .hero-kicker {
        color: #b9c8ff;
        text-transform: uppercase;
        letter-spacing: 2.4px;
        font-size: 10px;
        font-weight: 700;
    }

    .hero h1 {
        color: #fff;
        font-family: Manrope,sans-serif;
        font-size: clamp(31px,4vw,48px);
        letter-spacing: -1.8px;
        line-height: 1.08;
        margin: 13px 0 12px;
        font-weight: 800;
    }

    .hero p {
        color: #d5ddf7;
        font-size: 14px;
        line-height: 1.7;
        max-width: 620px;
        margin: 0;
    }

    .hero-chip {
        display: inline-block;
        margin-top: 22px;
        padding: 8px 12px;
        border: 1px solid rgba(255,255,255,.20);
        border-radius: 99px;
        color: #e8edff;
        background: rgba(255,255,255,.08);
        font-size: 11px;
        letter-spacing: .3px;
    }

    .section-heading {
        font-family: Manrope,sans-serif;
        font-size: 19px;
        font-weight: 800;
        letter-spacing: -.5px;
        color: #18223c;
        margin: 0 0 5px;
    }

    .section-sub {
        font-size: 12px;
        color: #78839a;
        margin-bottom: 16px;
    }

    .surface {
        background: linear-gradient(145deg,#ffffff 0%,#f9faff 100%);
        border: 1px solid #e6eaf3;
        border-radius: 20px;
        box-shadow: 0 12px 28px rgba(31,48,91,.07),
        0 2px 5px rgba(31,48,91,.035),
        inset 0 1px 0 #fff;
        padding: 22px 24px;
    }

    .metric {
        background: linear-gradient(145deg,#fff,#f5f7ff);
        border: 1px solid #e5e9f4;
        border-radius: 17px;
        padding: 17px 19px;
        box-shadow: 0 8px 20px rgba(31,48,91,.055),
        inset 0 1px 0 #fff;
    }

    .metric-label {
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 1.3px;
        color: #7d879b;
        font-weight: 700;
    }

    .metric-value {
        font-family: Manrope,sans-serif;
        font-size: 25px;
        font-weight: 800;
        color: #18223c;
        margin-top: 5px;
    }

    .metric-note {
        font-size: 10px;
        color: #8a94a8;
        margin-top: 2px;
    }

    .question-card {
        background: linear-gradient(145deg,#fff 0%,#f8faff 100%);
        border: 1px solid #e2e7f2;
        border-radius: 22px;
        padding: 25px 27px;
        margin: 15px 0;
        box-shadow: 0 16px 34px rgba(30,47,91,.085),
        0 3px 7px rgba(30,47,91,.035),
        inset 0 1px 0 white;
    }

    .question-label {
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 1.7px;
        color: #5269c9;
        font-weight: 800;
    }

    .question-text {
        font-family: Manrope,sans-serif;
        font-size: 21px;
        line-height: 1.48;
        font-weight: 750;
        color: #17213a;
        margin-top: 10px;
    }

    .question-meta {
        font-size: 11px;
        color: #8993a7;
        margin-top: 12px;
    }

    .progress-track {
        height: 7px;
        background: #e7ebf4;
        border-radius: 20px;
        overflow: hidden;
        margin: 10px 0 17px;
    }

    .progress-fill {
        height: 100%;
        border-radius: 20px;
        background: linear-gradient(90deg,#6e86ff,#3659e3);
        box-shadow: 0 2px 8px rgba(54,89,227,.28);
    }

    .result-hero {
        background:
            radial-gradient(circle at 90% 10%,rgba(134,157,255,.27),transparent 25%),
            linear-gradient(130deg,#111a33,#243d83);
        border-radius: 23px;
        padding: 30px;
        color: white;
        box-shadow: 0 18px 36px rgba(22,35,78,.18),
        inset 0 1px 0 rgba(255,255,255,.15);
    }

    .result-hero h2 {
        font-family: Manrope,sans-serif;
        color: white;
        font-size: 32px;
        margin: 0 0 7px;
        font-weight: 800;
    }

    .result-hero p {
        color: #d5ddf7;
        margin: 0;
        font-size: 13px;
    }

    .status-pill {
        display: inline-block;
        padding: 5px 9px;
        border-radius: 30px;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: .5px;
    }

    .correct-pill {
        background: #e7f6ef;
        color: #16734f;
    }

    .wrong-pill {
        background: #fff0f1;
        color: #b73549;
    }

    .neutral-pill {
        background: #edf1ff;
        color: #4058c5;
    }

    div.stButton > button {
        border-radius: 11px;
        border: 1px solid #dce2ef;
        min-height: 42px;
        font-weight: 700;
        font-size: 12px;
        letter-spacing: .15px;
        transition: all .18s ease;
        box-shadow: 0 3px 8px rgba(31,48,91,.045);
    }

    div.stButton > button:hover {
        border-color: #9aabf7;
        color: #2948c8;
        transform: translateY(-1px);
        box-shadow: 0 8px 16px rgba(54,89,227,.12);
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg,#526ff0,#3153d7);
        color: #fff;
        border: 1px solid #3858d5;
        box-shadow: 0 8px 16px rgba(54,89,227,.23);
    }

    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg,#4564e8,#2444c7);
        color: #fff;
    }

    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stSelectbox"] > div,
    div[data-testid="stTextArea"] textarea {
        border-radius: 11px !important;
    }

    div[role="radiogroup"] {
        gap: 9px;
    }

    div[role="radiogroup"] label {
        background: #fff;
        border: 1px solid #e3e8f2;
        border-radius: 12px;
        padding: 11px 14px;
        transition: all .15s ease;
    }

    div[role="radiogroup"] label:hover {
        border-color: #aab8f5;
        background: #f8f9ff;
    }

    div[role="radiogroup"] label[data-checked="true"] {
        border-color: #5873eb;
        background: #f0f3ff;
        box-shadow: 0 0 0 2px rgba(83,111,232,.08);
    }

    .sidebar-note {
        border: 1px solid rgba(255,255,255,.13);
        background: rgba(255,255,255,.06);
        border-radius: 13px;
        padding: 13px;
        color: #d6def5;
        font-size: 11px;
        line-height: 1.6;
    }

    .footer-line {
        text-align: center;
        color: #98a1b3;
        font-size: 10px;
        letter-spacing: 1px;
        margin-top: 42px;
    }

    .small-muted {
        font-size: 11px;
        color: #8791a5;
    }

    /* SIDEBAR BUTTON FIX */

    [data-testid="stSidebar"] div.stButton > button {
        background: linear-gradient(135deg, #526ff0, #3153d7) !important;
        color: #ffffff !important;
        border: 1px solid #5873eb !important;
        box-shadow: 0 6px 15px rgba(54, 89, 227, 0.25) !important;
    }

    [data-testid="stSidebar"] div.stButton > button:hover {
        background: linear-gradient(135deg, #4564e8, #2444c7) !important;
        color: #ffffff !important;
        transform: translateY(-1px);
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_api_key() -> str | None:
    """Read the API key from Streamlit secrets or environment."""

    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        secret_key = ""

    return secret_key or os.getenv("GROQ_API_KEY")


def clean_json_response(raw: str) -> dict[str, Any]:
    """Parse JSON even if the model adds Markdown fences."""

    cleaned = raw.strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )

    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        data = json.loads(cleaned)

    except json.JSONDecodeError:

        start = cleaned.find("{")
        end = cleaned.rfind("}")

        if start < 0 or end <= start:
            raise ValueError(
                "The AI response did not contain valid quiz data."
            )

        data = json.loads(cleaned[start:end + 1])

    if not isinstance(data, dict):
        raise ValueError(
            "The AI returned an unexpected response format."
        )

    return data


def validate_quiz(
    data: dict[str, Any],
    requested_count: int
) -> list[dict[str, Any]]:

    questions = data.get("questions")

    if not isinstance(questions, list) or not questions:
        raise ValueError(
            "The AI did not return any questions."
        )

    validated = []

    for item in questions[:requested_count]:

        if not isinstance(item, dict):
            continue

        question = str(
            item.get("question", "")
        ).strip()

        options = item.get("options")

        answer = str(
            item.get("answer", "")
        ).strip().upper()

        explanation = str(
            item.get("explanation", "")
        ).strip()

        if not question or not isinstance(options, dict):
            continue

        normalized = {}

        for key in ("A", "B", "C", "D"):

            value = options.get(key)

            if value is None or not str(value).strip():
                normalized = {}
                break

            normalized[key] = str(value).strip()

        if len(normalized) != 4 or answer not in normalized:
            continue

        validated.append(
            {
                "question": question,
                "options": normalized,
                "answer": answer,
                "explanation": explanation or
                "Review the concept and compare it with the correct option.",
            }
        )

    if len(validated) < requested_count:

        raise ValueError(
            f"The AI returned {len(validated)} valid questions "
            f"out of {requested_count}. Please try again."
        )

    return validated


def generate_quiz(
    topic: str,
    difficulty: str,
    count: int
) -> list[dict[str, Any]]:

    api_key = get_api_key()

    if not api_key:

        raise RuntimeError(
            "Groq API key is missing. Add GROQ_API_KEY in "
            "Streamlit Cloud → App settings → Secrets."
        )

    client = Groq(api_key=api_key)

    prompt = f"""
Create a high-quality multiple-choice assessment for:
Topic: {topic!r}

Requirements:
- Difficulty: {difficulty}
- Number of questions: exactly {count}
- Every question must test a meaningful concept.
- Avoid duplicate questions and repeated concepts.
- Keep questions self-contained and factually accurate.
- Provide exactly four plausible options.
- Only one option may be correct.
- Distractors must be credible but incorrect.
- Include a concise explanation for the correct answer.
- Match the requested difficulty consistently.
- Do not include an introduction, conclusion or markdown.
- Return valid JSON only.

Required JSON structure:

{{
  "questions": [
    {{
      "question": "Question text",
      "options": {{
        "A": "First option",
        "B": "Second option",
        "C": "Third option",
        "D": "Fourth option"
      }},
      "answer": "A",
      "explanation": "Concise explanation."
    }}
  ]
}}
"""

    try:

        completion = client.chat.completions.create(
            model=MODEL_ID,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an experienced assessment designer. "
                        "Create accurate, balanced educational MCQs "
                        "and return valid JSON only."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.55,
            max_completion_tokens=5000,
        )

    except Exception as exc:

        message = str(exc)

        if "429" in message or "rate_limit" in message.lower():

            raise RuntimeError(
                "Groq's free-tier rate limit has been reached. "
                "Wait for the limit to reset and try again."
            ) from exc

        if "401" in message or "authentication" in message.lower():

            raise RuntimeError(
                "Groq rejected the API key. Check GROQ_API_KEY "
                "in Streamlit Secrets."
            ) from exc

        if "404" in message or "model_not_found" in message.lower():

            raise RuntimeError(
                f"Groq could not access model {MODEL_ID}. "
                "Check current model access in your Groq account."
            ) from exc

        raise RuntimeError(
            f"Groq request failed: {message}"
        ) from exc

    raw = completion.choices[0].message.content or ""

    data = clean_json_response(raw)

    return validate_quiz(data, count)


def reset_to_setup() -> None:

    for key in (
        "quiz_data",
        "answers",
        "quiz_submitted",
        "question_index",
        "quiz_topic",
        "quiz_difficulty",
    ):

        st.session_state.pop(key, None)


def start_quiz(
    topic: str,
    difficulty: str,
    count: int
) -> None:

    with st.spinner("Building your assessment..."):

        questions = generate_quiz(
            topic,
            difficulty,
            count,
        )

    st.session_state.quiz_data = questions
    st.session_state.answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.question_index = 0
    st.session_state.quiz_topic = topic
    st.session_state.quiz_difficulty = difficulty


def score_quiz() -> tuple[int, int]:

    questions = st.session_state.quiz_data
    answers = st.session_state.answers

    score = sum(
        1
        for i, question in enumerate(questions)
        if answers.get(i) == question["answer"]
    )

    return score, len(questions)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        textwrap.dedent("""
        <div class="brand-row">
            <div class="brand-mark">Q</div>
            <div>
                <div class="brand-name">QUIZFORM</div>
                <div class="brand-sub">ASSESSMENT STUDIO</div>
            </div>
        </div>
        """),
        unsafe_allow_html=True,
    )

    st.markdown("### Workspace")

    st.caption(
        "Create focused assessments, practise concepts "
        "and review your performance."
    )

    st.markdown("---")

    st.markdown("**AI engine**")

    st.markdown(
        textwrap.dedent(f"""
        <div class="sidebar-note">
            <b>Groq Cloud</b><br>
            Model: {MODEL_ID}<br>
            Hosted inference · No local model required
        </div>
        """),
        unsafe_allow_html=True,
    )

    st.markdown("")

    st.markdown("**How it works**")

    st.caption("1. Define a topic and difficulty")
    st.caption("2. Generate a structured assessment")
    st.caption("3. Answer and submit")
    st.caption("4. Review explanations and results")

    st.markdown("---")

    st.caption("Designed for focused learning.")

    if st.button(
        "Create a new assessment",
        use_container_width=True
    ):

        reset_to_setup()
        st.rerun()


# ============================================================
# MAIN HEADER
# ============================================================

st.markdown(
    textwrap.dedent("""
    <div class="hero">
        <div class="hero-kicker">
            AI-powered learning workspace
        </div>

        <h1>Knowledge, put<br>to the test.</h1>

        <p>
            Build a focused assessment around any subject.
            Work through carefully structured questions,
            track your progress and understand the reasoning
            behind every answer.
        </p>

        <span class="hero-chip">
            PERSONALISED ASSESSMENTS
            &nbsp; / &nbsp;
            INSTANT FEEDBACK
        </span>
    </div>
    """),
    unsafe_allow_html=True,
)


# ============================================================
# QUIZ SETUP
# ============================================================

if "quiz_data" not in st.session_state:

    left, right = st.columns(
        [1.25, 0.75],
        gap="large",
    )

    with left:

        st.markdown(
            '<div class="section-heading">'
            'Build your assessment</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="section-sub">'
            'Set the scope. The assessment will be generated '
            'around your topic.</div>',
            unsafe_allow_html=True,
        )

        with st.container(border=True):

            topic = st.text_input(
                "Subject or topic",
                placeholder=(
                    "e.g. Information Security, Python, World History"
                ),
                help="Use a specific topic for focused questions.",
            )

            col_a, col_b = st.columns(2)

            with col_a:

                difficulty = st.selectbox(
                    "Difficulty",
                    ["Easy", "Medium", "Hard"],
                    index=1,
                )

            with col_b:

                count = st.selectbox(
                    "Number of questions",
                    [5, 8, 10, 12],
                    index=1,
                )

            st.markdown("")

            generate_clicked = st.button(
                "Generate assessment",
                type="primary",
                use_container_width=True,
            )

            if generate_clicked:

                if len(topic.strip()) < 3:

                    st.warning(
                        "Enter a topic with at least three characters."
                    )

                else:

                    try:

                        start_quiz(
                            topic.strip(),
                            difficulty,
                            int(count),
                        )

                        st.rerun()

                    except Exception as exc:

                        st.error(str(exc))

    with right:

        st.markdown(
            '<div class="section-heading">'
            'Assessment overview</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="section-sub">'
            'A structured practice session.</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            textwrap.dedent("""
            <div class="surface">

                <div class="metric-label">
                    QUESTION FORMAT
                </div>

                <div style="
                    font-family:Manrope;
                    font-size:22px;
                    font-weight:800;
                    color:#18223c;
                    margin:5px 0 3px;
                ">
                    Single-answer MCQ
                </div>

                <div class="small-muted">
                    Four answer choices · One correct response
                </div>

                <hr style="
                    border:0;
                    border-top:1px solid #e8ebf3;
                    margin:18px 0;
                ">

                <div class="metric-label">
                    LEARNING SUPPORT
                </div>

                <div style="
                    font-size:13px;
                    font-weight:700;
                    color:#26324e;
                    margin-top:7px;
                ">
                    Explanations included
                </div>

                <div class="small-muted">
                    Review the reasoning after submitting.
                </div>

                <hr style="
                    border:0;
                    border-top:1px solid #e8ebf3;
                    margin:18px 0;
                ">

                <div class="metric-label">
                    SESSION FLOW
                </div>

                <div style="
                    font-size:13px;
                    font-weight:700;
                    color:#26324e;
                    margin-top:7px;
                ">
                    One question at a time
                </div>

                <div class="small-muted">
                    Navigate at your own pace and submit when ready.
                </div>

            </div>
            """),
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="footer-line">'
        'QUIZFORM &nbsp; · &nbsp; AI ASSESSMENT STUDIO'
        '</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# ACTIVE QUIZ
# ============================================================

else:

    questions = st.session_state.quiz_data

    total = len(questions)

    current = st.session_state.question_index

    submitted = st.session_state.quiz_submitted

    topic = st.session_state.quiz_topic

    difficulty = st.session_state.quiz_difficulty

    if not submitted:

        answered = len(st.session_state.answers)

        progress = answered / total

        metric_cols = st.columns(3)

        metrics = [
            ("SUBJECT", topic, "Assessment topic"),
            ("DIFFICULTY", difficulty, "Selected level"),
            ("COMPLETION", f"{answered}/{total}", "Questions answered"),
        ]

        for col, (label, value, note) in zip(
            metric_cols,
            metrics
        ):

            with col:

                st.markdown(
                    f'<div class="metric">'
                    f'<div class="metric-label">{label}</div>'
                    f'<div class="metric-value" '
                    f'style="font-size:20px;">{value}</div>'
                    f'<div class="metric-note">{note}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        st.markdown("")

        st.markdown(
            f'<div class="progress-track">'
            f'<div class="progress-fill" '
            f'style="width:{progress*100:.1f}%"></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        q = questions[current]

        st.markdown(
            f'<div class="question-card">'
            f'<div class="question-label">'
            f'QUESTION {current+1:02d} '
            f'<span style="color:#a2aabd;">/ {total:02d}</span>'
            f'</div>'
            f'<div class="question-text">'
            f'{q["question"]}'
            f'</div>'
            f'<div class="question-meta">'
            f'Select one answer to continue. '
            f'Your response is saved automatically.'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        option_labels = {
            key: f"{key}   {value}"
            for key, value in q["options"].items()
        }

        existing = st.session_state.answers.get(current)

        option_keys = list(option_labels.keys())

        default_index = (
            option_keys.index(existing)
            if existing in option_keys
            else None
        )

        selected = st.radio(
            "Choose your answer",
            options=option_keys,
            format_func=lambda key: option_labels[key],
            index=default_index,
            key=f"answer_{current}",
            label_visibility="collapsed",
        )

        if selected:

            st.session_state.answers[current] = selected

        st.markdown("")

        nav_left, nav_mid, nav_right = st.columns(
            [1, 1, 1]
        )

        with nav_left:

            if st.button(
                "Previous",
                disabled=current == 0,
                use_container_width=True,
            ):

                st.session_state.question_index = max(
                    0,
                    current - 1,
                )

                st.rerun()

        with nav_mid:

            st.markdown(
                f'<div style="text-align:center;'
                f'padding-top:12px;color:#7d879b;'
                f'font-size:11px;">'
                f'{current+1} OF {total}'
                f'</div>',
                unsafe_allow_html=True,
            )

        with nav_right:

            if current < total - 1:

                if st.button(
                    "Next question",
                    type="primary",
                    use_container_width=True,
                ):

                    st.session_state.question_index = current + 1

                    st.rerun()

            else:

                if st.button(
                    "Submit assessment",
                    type="primary",
                    use_container_width=True,
                ):

                    if len(st.session_state.answers) < total:

                        st.warning(
                            "Please answer every question before submitting."
                        )

                    else:

                        st.session_state.quiz_submitted = True

                        st.rerun()

        if len(st.session_state.answers) < total:

            st.caption(
                f"{total - len(st.session_state.answers)} "
                "question(s) remaining."
            )

        else:

            st.caption(
                "All questions answered. Submit when you are ready."
            )


    # ========================================================
    # RESULTS AND ANSWER REVIEW
    # ========================================================

    else:

        score, total = score_quiz()

        percentage = round(
            (score / total) * 100
        ) if total else 0

        if percentage >= 85:

            performance = "Excellent performance"

            description = (
                "You demonstrated a strong understanding of this topic."
            )

        elif percentage >= 65:

            performance = "Good progress"

            description = (
                "You have a solid foundation. "
                "Review the missed concepts to improve."
            )

        elif percentage >= 40:

            performance = "Developing understanding"

            description = (
                "You are building familiarity. "
                "Use the explanations to strengthen key concepts."
            )

        else:

            performance = "More practice recommended"

            description = (
                "Revisit the core ideas, then try another assessment."
            )

        st.markdown(
            f'<div class="result-hero">'
            f'<div class="hero-kicker">ASSESSMENT COMPLETE</div>'
            f'<h2>{performance}</h2>'
            f'<p>{description}</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.markdown("")

        c1, c2, c3 = st.columns(3)

        result_metrics = [
            (c1, "YOUR SCORE", f"{score}/{total}", "Correct responses"),
            (c2, "PERCENTAGE", f"{percentage}%", "Overall accuracy"),
            (c3, "TO REVIEW", str(total-score), "Incorrect responses"),
        ]

        for col, label, value, note in result_metrics:

            with col:

                st.markdown(
                    f'<div class="metric">'
                    f'<div class="metric-label">{label}</div>'
                    f'<div class="metric-value">{value}</div>'
                    f'<div class="metric-note">{note}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        st.markdown("")

        st.markdown(
            '<div class="section-heading">'
            'Answer review</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="section-sub">'
            'Review each response and the explanation '
            'behind the correct answer.'
            '</div>',
            unsafe_allow_html=True,
        )

        for i, q in enumerate(questions):

            chosen = st.session_state.answers.get(i)

            correct = q["answer"]

            is_correct = chosen == correct

            pill_class = (
                "correct-pill"
                if is_correct
                else "wrong-pill"
            )

            status = (
                "CORRECT"
                if is_correct
                else "INCORRECT"
            )

            with st.expander(
                f"Question {i+1}: {q['question']}",
                expanded=(not is_correct),
            ):

                st.markdown(
                    f'<span class="status-pill {pill_class}">'
                    f'{status}</span>',
                    unsafe_allow_html=True,
                )

                st.markdown("")

                for key, value in q["options"].items():

                    if key == correct:

                        st.markdown(
                            f"**{key}. {value}** — Correct answer"
                        )

                    elif key == chosen:

                        st.markdown(
                            f"**{key}. {value}** — Your answer"
                        )

                    else:

                        st.markdown(
                            f"{key}. {value}"
                        )

                st.markdown("")

                st.markdown(
                    f"**Explanation:** {q['explanation']}"
                )

        st.markdown("")

        col_a, col_b = st.columns(2)

        with col_a:

            if st.button(
                "Generate another assessment",
                type="primary",
                use_container_width=True,
            ):

                reset_to_setup()

                st.rerun()

        with col_b:

            if st.button(
                "Review questions again",
                use_container_width=True,
            ):

                st.session_state.quiz_submitted = False

                st.session_state.question_index = 0

                st.rerun()

        st.markdown(
            '<div class="footer-line">'
            'QUIZFORM &nbsp; · &nbsp; SESSION RESULTS'
            '</div>',
            unsafe_allow_html=True,
        )
