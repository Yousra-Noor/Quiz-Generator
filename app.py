"""
AI Quiz Generator
-----------------
A modern, premium quiz generator built with Streamlit + Groq (free models).

Run:
    pip install -r requirements.txt
    streamlit run app.py
"""

import json
import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# ----------------------------------------------------------------------------
# Page config
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="expanded",
)

# Free-tier Groq models
MODELS = {
    "Llama 3.3 70B (best quality)": "llama-3.3-70b-versatile",
    "Llama 3.1 8B (fastest)": "llama-3.1-8b-instant",
}

# ----------------------------------------------------------------------------
# Premium dark theme (custom CSS)
# ----------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
    background:
        radial-gradient(900px 500px at 10% -10%, rgba(139, 92, 246, 0.25), transparent 60%),
        radial-gradient(800px 500px at 100% 0%, rgba(6, 182, 212, 0.18), transparent 55%),
        #0b0d17;
    color: #e8eaf6;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; max-width: 820px; }

/* Hero */
.hero { text-align: center; padding: 1.5rem 0 1rem; }
.hero .badge {
    display: inline-block; padding: 6px 14px; border-radius: 999px;
    font-size: 12px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase;
    color: #c4b5fd; background: rgba(139, 92, 246, 0.12);
    border: 1px solid rgba(139, 92, 246, 0.35); margin-bottom: 14px;
}
.hero h1 {
    font-size: 3rem; font-weight: 800; line-height: 1.1; margin: 0 0 10px;
    background: linear-gradient(135deg, #ffffff 0%, #c4b5fd 45%, #67e8f9 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero p { color: #9aa0c3; font-size: 1.05rem; margin: 0; }

/* Glass cards */
.glass {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 18px; padding: 22px 24px; margin: 14px 0;
    backdrop-filter: blur(12px);
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.35);
}
.q-num {
    font-size: 12px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase;
    color: #a78bfa; margin-bottom: 6px;
}
.q-text { font-size: 1.15rem; font-weight: 600; color: #f4f5ff; margin-bottom: 6px; }

/* Result states */
.correct { border-left: 4px solid #34d399; }
.wrong   { border-left: 4px solid #f87171; }
.answer-line { font-size: .95rem; margin: 4px 0; }
.answer-line.ok  { color: #6ee7b7; }
.answer-line.bad { color: #fca5a5; }
.explain {
    margin-top: 10px; padding: 12px 14px; border-radius: 12px;
    background: rgba(139, 92, 246, 0.10); color: #d8d4f5; font-size: .93rem;
}

/* Score */
.score-wrap { text-align: center; padding: 28px 10px; }
.score-big {
    font-size: 4.2rem; font-weight: 800; line-height: 1;
    background: linear-gradient(135deg, #a78bfa, #22d3ee);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.score-label { color: #9aa0c3; margin-top: 6px; font-size: 1rem; }

/* Stat chips */
.chips { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; margin: 10px 0 4px; }
.chip {
    padding: 6px 14px; border-radius: 999px; font-size: 13px; font-weight: 500;
    color: #cfd3f0; background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.1);
}

/* Buttons */
.stButton > button, .stDownloadButton > button {
    width: 100%; border: 0; border-radius: 14px; padding: 0.75rem 1.2rem;
    font-weight: 700; font-size: 1rem; color: white;
    background: linear-gradient(135deg, #7c3aed 0%, #4f46e5 50%, #06b6d4 100%);
    box-shadow: 0 8px 24px rgba(124, 58, 237, 0.35);
    transition: transform .15s ease, box-shadow .15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-2px); box-shadow: 0 12px 30px rgba(124, 58, 237, 0.5); color: white;
}

/* Inputs */
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
    background: rgba(255, 255, 255, 0.05) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 12px !important; color: #f1f2ff !important;
}
section[data-testid="stSidebar"] {
    background: rgba(12, 14, 26, 0.9); border-right: 1px solid rgba(255, 255, 255, 0.07);
}
.stRadio label { color: #e2e4fa !important; }
.stProgress > div > div > div > div { background: linear-gradient(90deg, #7c3aed, #06b6d4); }
</style>
""",
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Session state
# ----------------------------------------------------------------------------
defaults = {"quiz": None, "submitted": False, "meta": {}}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)


# ----------------------------------------------------------------------------
# Quiz generation
# ----------------------------------------------------------------------------
def generate_quiz(api_key: str, model: str, topic: str, difficulty: str, n: int, extra: str):
    client = Groq(api_key=api_key)

    system_prompt = (
        "You are an expert quiz creator. Respond ONLY with valid JSON in this exact schema:\n"
        '{"questions": [{"question": "string", "options": ["A", "B", "C", "D"], '
        '"answer_index": 0, "explanation": "string"}]}\n'
        "Rules: exactly 4 options per question, exactly one correct option, "
        "answer_index is the 0-based index of the correct option, "
        "explanations are short (1-2 sentences), no duplicate questions, "
        "do not prefix options with letters like 'A)'."
    )
    user_prompt = (
        f"Create a {difficulty} difficulty multiple-choice quiz with exactly {n} questions "
        f"about: {topic}."
    )
    if extra.strip():
        user_prompt += f"\nExtra instructions: {extra.strip()}"

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        response_format={"type": "json_object"},
    )

    data = json.loads(response.choices[0].message.content)
    questions = data.get("questions", [])

    # Validate / clean
    clean = []
    for q in questions:
        opts = q.get("options", [])
        idx = q.get("answer_index")
        if (
            q.get("question")
            and isinstance(opts, list)
            and len(opts) == 4
            and isinstance(idx, int)
            and 0 <= idx < 4
        ):
            clean.append(
                {
                    "question": q["question"],
                    "options": [str(o) for o in opts],
                    "answer_index": idx,
                    "explanation": q.get("explanation", ""),
                }
            )
    if not clean:
        raise ValueError("The model returned no valid questions. Please try again.")
    return clean


# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    env_key = os.getenv("GROQ_API_KEY", "")
    api_key = st.text_input(
        "Groq API key",
        value=env_key,
        type="password",
        placeholder="gsk_...",
        help="Get a free key at console.groq.com",
    )
    model_label = st.selectbox("Model", list(MODELS.keys()))
    st.caption("Both models are available on Groq's free tier.")
    st.divider()
    st.markdown(
        "<span style='color:#9aa0c3;font-size:13px'>"
        "Free key: <a href='https://console.groq.com/keys' target='_blank'>console.groq.com/keys</a>"
        "</span>",
        unsafe_allow_html=True,
    )

# ----------------------------------------------------------------------------
# Hero
# ----------------------------------------------------------------------------
st.markdown(
    """
<div class="hero">
    <div class="badge">⚡ Powered by Groq</div>
    <h1>AI Quiz Generator</h1>
    <p>Turn any topic into an instant, interactive quiz.</p>
</div>
""",
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Setup form (shown when there is no active quiz)
# ----------------------------------------------------------------------------
if st.session_state.quiz is None:
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    topic = st.text_input("📚 Topic", placeholder="e.g. Python programming, World War II, Photosynthesis")
    c1, c2 = st.columns(2)
    with c1:
        difficulty = st.selectbox("🎯 Difficulty", ["Easy", "Medium", "Hard"], index=1)
    with c2:
        num_q = st.slider("🔢 Questions", 3, 20, 5)
    extra = st.text_area(
        "✍️ Extra instructions (optional)",
        placeholder="e.g. Focus on practical examples, make it exam-style...",
        height=80,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("✨ Generate Quiz"):
        if not api_key:
            st.error("Please add your Groq API key in the sidebar.")
        elif not topic.strip():
            st.warning("Please enter a topic.")
        else:
            with st.spinner("Crafting your quiz..."):
                try:
                    st.session_state.quiz = generate_quiz(
                        api_key, MODELS[model_label], topic.strip(), difficulty, num_q, extra
                    )
                    st.session_state.meta = {
                        "topic": topic.strip(),
                        "difficulty": difficulty,
                        "model": MODELS[model_label],
                    }
                    st.session_state.submitted = False
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not generate quiz: {e}")

# ----------------------------------------------------------------------------
# Quiz view
# ----------------------------------------------------------------------------
else:
    quiz = st.session_state.quiz
    meta = st.session_state.meta
    total = len(quiz)

    st.markdown(
        f"""
<div class="chips">
    <span class="chip">📚 {meta['topic']}</span>
    <span class="chip">🎯 {meta['difficulty']}</span>
    <span class="chip">🔢 {total} questions</span>
</div>
""",
        unsafe_allow_html=True,
    )

    # ----- Taking the quiz -----
    if not st.session_state.submitted:
        answered = sum(1 for i in range(total) if st.session_state.get(f"q_{i}") is not None)
        st.progress(answered / total, text=f"{answered}/{total} answered")

        for i, q in enumerate(quiz):
            st.markdown(
                f"""
<div class="glass">
    <div class="q-num">Question {i + 1} of {total}</div>
    <div class="q-text">{q['question']}</div>
</div>
""",
                unsafe_allow_html=True,
            )
            st.radio(
                f"Question {i + 1}",
                q["options"],
                index=None,
                key=f"q_{i}",
                label_visibility="collapsed",
            )

        st.write("")
        b1, b2 = st.columns([2, 1])
        with b1:
            if st.button("🚀 Submit Quiz"):
                if answered < total:
                    st.warning("Please answer all questions before submitting.")
                else:
                    st.session_state.submitted = True
                    st.rerun()
        with b2:
            if st.button("↩ New Quiz"):
                for i in range(total):
                    st.session_state.pop(f"q_{i}", None)
                st.session_state.quiz = None
                st.rerun()

    # ----- Results -----
    else:
        score = 0
        report = []
        for i, q in enumerate(quiz):
            chosen = st.session_state.get(f"q_{i}")
            correct_text = q["options"][q["answer_index"]]
            is_correct = chosen == correct_text
            score += int(is_correct)
            report.append(
                {
                    "question": q["question"],
                    "your_answer": chosen,
                    "correct_answer": correct_text,
                    "is_correct": is_correct,
                    "explanation": q["explanation"],
                }
            )

        pct = round(score / total * 100)
        if pct >= 80:
            msg = "🏆 Outstanding!"
        elif pct >= 50:
            msg = "👏 Nice work, keep going!"
        else:
            msg = "💪 Good start, review and try again!"

        st.markdown(
            f"""
<div class="glass score-wrap">
    <div class="score-big">{score}/{total}</div>
    <div class="score-label">{pct}% &nbsp;•&nbsp; {msg}</div>
</div>
""",
            unsafe_allow_html=True,
        )
        st.progress(score / total)

        for i, r in enumerate(report):
            css = "correct" if r["is_correct"] else "wrong"
            icon = "✅" if r["is_correct"] else "❌"
            wrong_line = (
                ""
                if r["is_correct"]
                else f"<div class='answer-line bad'>Your answer: {r['your_answer']}</div>"
            )
            st.markdown(
                f"""
<div class="glass {css}">
    <div class="q-num">{icon} Question {i + 1}</div>
    <div class="q-text">{r['question']}</div>
    {wrong_line}
    <div class="answer-line ok">Correct answer: {r['correct_answer']}</div>
    <div class="explain">💡 {r['explanation']}</div>
</div>
""",
                unsafe_allow_html=True,
            )

        export = {
            "topic": meta["topic"],
            "difficulty": meta["difficulty"],
            "model": meta["model"],
            "date": datetime.now().isoformat(timespec="seconds"),
            "score": f"{score}/{total}",
            "results": report,
        }

        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("🔁 Retake"):
                for i in range(total):
                    st.session_state.pop(f"q_{i}", None)
                st.session_state.submitted = False
                st.rerun()
        with c2:
            if st.button("✨ New Quiz"):
                for i in range(total):
                    st.session_state.pop(f"q_{i}", None)
                st.session_state.quiz = None
                st.session_state.submitted = False
                st.rerun()
        with c3:
            st.download_button(
                "⬇ Export",
                data=json.dumps(export, indent=2),
                file_name="quiz_results.json",
                mime="application/json",
            )
