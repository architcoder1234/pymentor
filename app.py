"""PyMentor — Personal Python Q&A Assistant & Adaptive Learning Workspace."""

from __future__ import annotations

import html
import time

import plotly.graph_objects as go
import streamlit as st

import chat_storage
from chatbot_engine import DEFAULT_THRESHOLD, PythonQABot, load_knowledge_base
from code_runner import analyze_python_code
from coding_game import GAME_LEVELS, evaluate_level, get_rank
from arcade_games import (
    BLITZ_CARDS,
    BUG_HUNT_LEVELS,
    ESCAPE_MISSIONS,
    OUTPUT_ARCADE_CARDS,
    PYWORDLE_LEVELS,
    SCRAMBLE_PUZZLES,
    evaluate_bug_hunt,
    evaluate_scramble,
    score_pywordle_guess,
)
from learning_engine import (
    DAILY_CHALLENGES,
    LEARNING_ROADMAP,
    compute_topic_mastery,
    explain_python_error,
    get_featured_daily_challenge,
    recommend_weak_topics,
)


QUIZ_QUESTIONS = [
    {
        "id": "functions-parameters",
        "topic": "Functions",
        "difficulty": "beginner",
        "question": "Which keyword starts a named function definition in Python?",
        "options": ["func", "def", "function", "lambda"],
        "answer": "def",
        "explanation": "Named functions use `def`; `lambda` creates a single-expression anonymous function.",
    },
    {
        "id": "collections-tuple",
        "topic": "Lists, tuples, sets and dictionaries",
        "difficulty": "beginner",
        "question": "Which built-in collection is immutable and preserves order?",
        "options": ["list", "set", "tuple", "dictionary"],
        "answer": "tuple",
        "explanation": "A tuple keeps item order and cannot be modified after creation.",
    },
    {
        "id": "loops-range",
        "topic": "Loops",
        "difficulty": "beginner",
        "question": "How many values does `range(3)` produce?",
        "options": ["2", "3", "4", "It never stops"],
        "answer": "3",
        "explanation": "`range(3)` yields 0, 1, and 2 — three values, stopping before 3.",
    },
    {
        "id": "exceptions-finally",
        "topic": "Exception handling",
        "difficulty": "intermediate",
        "question": "Which block runs whether an exception occurred or not?",
        "options": ["except", "else", "finally", "raise"],
        "answer": "finally",
        "explanation": "`finally` always runs after `try`/`except`, making it useful for cleanup.",
    },
    {
        "id": "strings-immutable",
        "topic": "Strings",
        "difficulty": "beginner",
        "question": "What happens if you assign to a single index of a Python string (e.g. `s[0] = 'A'`)?",
        "options": [
            "The character changes in place",
            "A new string is created automatically",
            "Python raises a TypeError",
            "The string converts to a list",
        ],
        "answer": "Python raises a TypeError",
        "explanation": "Strings are immutable in Python, so item assignment raises `TypeError`.",
    },
    {
        "id": "equality-vs-is",
        "topic": "Operators",
        "difficulty": "intermediate",
        "question": "If `a = [1, 2]` and `b = [1, 2]`, what do `a == b` and `a is b` evaluate to?",
        "options": ["True and True", "True and False", "False and True", "False and False"],
        "answer": "True and False",
        "explanation": "`==` compares values, while `is` checks object identity in memory.",
    },
    {
        "id": "list-comprehension",
        "topic": "Lists, tuples, sets and dictionaries",
        "difficulty": "intermediate",
        "question": "What does `[x * 2 for x in [1, 2, 3] if x > 1]` return?",
        "options": ["[2, 4, 6]", "[4, 6]", "[2, 3]", "[1, 4, 6]"],
        "answer": "[4, 6]",
        "explanation": "Only `2` and `3` satisfy `x > 1`, and each is doubled to give `[4, 6]`.",
    },
    {
        "id": "generators-yield",
        "topic": "Loops",
        "difficulty": "advanced",
        "question": "Which keyword turns a function into a lazy generator?",
        "options": ["return", "yield", "async", "next"],
        "answer": "yield",
        "explanation": "`yield` pauses the function and produces values one at a time on demand.",
    },
    {
        "id": "file-with",
        "topic": "File handling",
        "difficulty": "intermediate",
        "question": "Why is `with open(...) as f:` preferred over calling `open()` alone?",
        "options": [
            "It reads binary files faster",
            "It automatically closes the file even if an error occurs",
            "It creates missing directories automatically",
            "It skips UTF-8 encoding checks",
        ],
        "answer": "It automatically closes the file even if an error occurs",
        "explanation": "The `with` context manager guarantees the file handle is closed cleanly.",
    },
    {
        "id": "ml-split",
        "topic": "Basic machine learning",
        "difficulty": "advanced",
        "question": "Why do we split data into training and test sets before fitting a model?",
        "options": [
            "To make the CSV file smaller",
            "To evaluate how well the model generalizes to unseen data",
            "Because scikit-learn rejects datasets with more than 100 rows",
            "To remove missing values automatically",
        ],
        "answer": "To evaluate how well the model generalizes to unseen data",
        "explanation": "Testing on held-out data reveals whether the model generalizes.",
    },
    {
        "id": "recursion-base-case",
        "topic": "Functions",
        "difficulty": "intermediate",
        "question": "What happens if a recursive function in Python has no base case?",
        "options": [
            "It returns None automatically",
            "It converts into a for loop",
            "It raises a RecursionError",
            "It pauses like a generator",
        ],
        "answer": "It raises a RecursionError",
        "explanation": "Without a base case, Python exceeds max recursion depth and raises `RecursionError`.",
    },
    {
        "id": "pandas-isnull",
        "topic": "Pandas",
        "difficulty": "intermediate",
        "question": "Which pandas expression counts missing (NaN) values in each column?",
        "options": [
            "df.describe().sum()",
            "df.isnull().sum()",
            "df.dropna().count()",
            "df.dtypes.sum()",
        ],
        "answer": "df.isnull().sum()",
        "explanation": "`df.isnull()` produces a boolean DataFrame and `.sum()` counts `True` per column.",
    },
]

SAMPLE_PROMPTS = [
    "When should I use a list vs a tuple?",
    "What is the difference between == and is?",
    "How do list comprehensions work?",
    "How do I debug Python code?",
]

st.set_page_config(page_title="PyMentor — Python Learning Assistant", page_icon="🐍", layout="wide")

CUSTOM_CSS = """
<style>
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; }
.stApp { background: #0B1120; }
.block-container { padding-top: 1.4rem; padding-bottom: 2.5rem; }
.hero-box {
    position: relative;
    overflow: hidden;
    background: linear-gradient(125deg, #0F172A 0%, #1E3A8A 48%, #0F172A 100%);
    background-size: 220% 220%;
    animation: heroMesh 10s ease infinite;
    border: 1px solid rgba(59, 130, 246, 0.35);
    border-left: 4px solid #3B82F6;
    border-radius: 14px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 14px 30px -10px rgba(37, 99, 235, 0.28);
}
.hero-box::before {
    content: "";
    position: absolute;
    inset: -40%;
    background-image:
        linear-gradient(rgba(59, 130, 246, 0.13) 1px, transparent 1px),
        linear-gradient(90deg, rgba(59, 130, 246, 0.13) 1px, transparent 1px);
    background-size: 28px 28px;
    transform: perspective(420px) rotateX(55deg);
    animation: gridDrift 12s linear infinite;
    pointer-events: none;
}
@keyframes heroMesh {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes gridDrift {
    0% { background-position: 0 0; }
    100% { background-position: 0 56px; }
}
.hero-title { position: relative; font-size: 1.65rem; font-weight: 700; color: #F8FAFC; margin: 0 0 0.25rem 0; }
.hero-sub { position: relative; font-size: 0.92rem; color: #CBD5E1; margin: 0; }
.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    border: 1px solid rgba(59, 130, 246, 0.28) !important;
    box-shadow: 0 4px 0 rgba(15, 23, 42, 0.9), 0 6px 14px rgba(0, 0, 0, 0.35) !important;
    transition: transform 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    border-color: #60A5FA !important;
    box-shadow: 0 6px 0 rgba(15, 23, 42, 0.9), 0 10px 20px rgba(37, 99, 235, 0.25) !important;
}
.stButton > button:active {
    transform: translateY(2px) !important;
    box-shadow: 0 1px 0 rgba(15, 23, 42, 0.9) !important;
}
div[data-testid="stCodeBlock"] {
    border-radius: 12px !important;
    border: 1px solid rgba(59, 130, 246, 0.22) !important;
}
.chip {
    display: inline-block;
    padding: 0.18rem 0.55rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-right: 0.35rem;
}
.chip-blue { background: rgba(59, 130, 246, 0.18); color: #60A5FA; }
.chip-green { background: rgba(34, 197, 94, 0.18); color: #4ADE80; }
.chip-amber { background: rgba(245, 158, 11, 0.18); color: #FBBF24; }
.chip-red { background: rgba(239, 68, 68, 0.18); color: #F87171; }
.chip-slate { background: rgba(148, 163, 184, 0.14); color: #CBD5E1; }
.flash-wrap { perspective: 1100px; height: 220px; margin-bottom: 1rem; }
.flash-inner { position: relative; width: 100%; height: 100%; transform-style: preserve-3d; transition: transform 0.6s ease; }
.flash-wrap:hover .flash-inner { transform: rotateY(180deg); }
.flash-front, .flash-back {
    position: absolute; inset: 0; backface-visibility: hidden; -webkit-backface-visibility: hidden;
    border-radius: 12px; padding: 1rem 1.15rem; background: #111827; border: 1px solid #1E293B;
    display: flex; flex-direction: column; justify-content: space-between; overflow: hidden;
}
.flash-back { transform: rotateY(180deg); border-color: #3B82F6; background: #0F172A; }
div[data-testid="stChatMessage"] {
    background: rgba(17, 24, 39, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 18px 18px 18px 4px;
    padding: 0.85rem 1.05rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 10px 22px -6px rgba(0, 0, 0, 0.50), 0 3px 0 rgba(30, 41, 59, 0.85);
}
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: rgba(30, 58, 138, 0.28);
    border-color: rgba(59, 130, 246, 0.35);
    border-radius: 18px 18px 4px 18px;
    box-shadow: 0 10px 22px -6px rgba(37, 99, 235, 0.22), 0 3px 0 rgba(30, 64, 175, 0.55);
}
.typing-wrap {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 0.55rem 0.9rem;
    background: rgba(17, 24, 39, 0.88);
    border: 1px solid rgba(59, 130, 246, 0.30);
    border-radius: 16px 16px 16px 4px;
    color: #93C5FD;
    font-size: 0.85rem;
}
.typing-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #60A5FA;
    animation: typingBounce 1.1s infinite ease-in-out;
}
.typing-dot:nth-child(2) { animation-delay: 0.16s; }
.typing-dot:nth-child(3) { animation-delay: 0.32s; }
@keyframes typingBounce {
    0%, 80%, 100% { transform: translateY(0); opacity: 0.45; }
    40% { transform: translateY(-5px); opacity: 1; }
}
div[data-testid="stMetric"] {
    background: #111827;
    border: 1px solid #1E293B;
    border-radius: 10px;
    padding: 0.7rem 0.95rem;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_resource
def load_entries():
    return load_knowledge_base()


def _export_study_notes(history: list[dict]) -> str:
    lines = ["# PyMentor Study Notes\n"]
    for msg in history:
        if msg["role"] == "user":
            lines.append(f"## Q: {msg['content']}\n")
        else:
            if msg.get("topic"):
                lines.append(f"**Topic:** {msg['topic']} ({msg.get('difficulty', 'general')})\n")
            lines.append(f"{msg['content']}\n")
            if msg.get("example"):
                lines.append(f"```python\n{msg['example']}\n```\n")
            if msg.get("practice"):
                lines.append(f"> **Practice:** {msg['practice']}\n")
            lines.append("---\n")
    return "\n".join(lines)


def _show_typing_indicator() -> None:
    slot = st.empty()
    slot.markdown(
        """
        <div class="typing-wrap">
          <span>PyMentor is searching notes</span>
          <span class="typing-dot"></span>
          <span class="typing-dot"></span>
          <span class="typing-dot"></span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    time.sleep(0.35)
    slot.empty()


def handle_question(question_text: str, bot: PythonQABot) -> None:
    user_msg = {"role": "user", "content": question_text}
    st.session_state.chat_history.append(user_msg)
    chat_storage.save_message(role="user", content=question_text)
    _show_typing_indicator()

    result = bot.answer(question_text)
    entry = result["entry"]
    assistant_msg = {
        "role": "assistant",
        "content": result["answer"],
        "topic": entry["topic"] if entry else None,
        "difficulty": entry.get("difficulty") if entry else None,
        "matched_question": result["matched_question"],
        "score": result["score"],
        "example": entry.get("example") if entry else None,
        "practice": entry.get("practice") if entry else None,
        "top_matches": result.get("top_matches", []),
        "matched_terms": result.get("matched_terms", []),
    }
    st.session_state.chat_history.append(assistant_msg)
    chat_storage.save_message(**assistant_msg)


def render_assistant_message(message: dict, msg_index: int, bot: PythonQABot) -> None:
    st.markdown(message["content"])
    if message.get("example"):
        st.code(message["example"], language="python")
    if message.get("practice"):
        st.info(f"**Try it yourself:** {message['practice']}")
    if message.get("topic"):
        diff = message.get("difficulty") or "general"
        level_chip = "chip-green" if diff == "beginner" else "chip-amber" if diff == "intermediate" else "chip-blue"
        st.markdown(
            f"<span class='chip chip-blue'>{html.escape(message['topic'])}</span>"
            f"<span class='chip {level_chip}'>{html.escape(diff)}</span>"
            f"<span class='chip chip-slate'>Similarity: {message['score']:.0%}</span>",
            unsafe_allow_html=True,
        )
        st.caption(f"Selected entry: {message['matched_question']}")

    top_matches = message.get("top_matches") or []
    matched_terms = message.get("matched_terms") or []
    if not message.get("topic") and top_matches:
        st.markdown("**Did you mean one of these?**")
        for s_idx, suggestion in enumerate(top_matches):
            if st.button(f"{suggestion['question']} ({suggestion['score']:.0%})", key=f"suggest_{msg_index}_{s_idx}"):
                handle_question(suggestion["question"], bot)
                st.rerun()

    if top_matches or matched_terms:
        with st.expander("Explain Retrieval (Why this answer?)"):
            if matched_terms:
                terms_html = "".join(f"<span class='chip chip-slate'>{html.escape(t)}</span>" for t in matched_terms)
                st.markdown(f"**Matched terms:** {terms_html}", unsafe_allow_html=True)
            if top_matches:
                st.markdown("**Top candidate entries (cosine similarity, not probability):**")
                for rank, cand in enumerate(top_matches, start=1):
                    st.caption(f"{rank}. {cand['question']} — {cand['topic']} ({cand['score']:.1%})")


try:
    entries = load_entries()
except ValueError as error:
    st.error(f"Could not load knowledge base: {error}")
    st.stop()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = chat_storage.load_messages()
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "learn_topic_filter" not in st.session_state:
    st.session_state.learn_topic_filter = "All topics"
if "pymentor_nav" not in st.session_state:
    st.session_state.pymentor_nav = "Chat Tutor"
if "quiz_topic_filter" not in st.session_state:
    st.session_state.quiz_topic_filter = "All topics"

NAV_PAGES = [
    "Chat Tutor",
    "Learn Python",
    "Quiz (Adaptive)",
    "Coding Challenges",
    "Python Arcade",
    "Mistake Notebook",
    "Error Explainer",
    "Learning Roadmap",
    "Progress Dashboard",
]

with st.sidebar:
    st.markdown("### PyMentor")
    page = st.radio("Navigation", NAV_PAGES, key="pymentor_nav", label_visibility="collapsed")
    st.divider()
    threshold = st.slider(
        "Similarity cutoff",
        min_value=0.15,
        max_value=0.65,
        value=float(DEFAULT_THRESHOLD),
        step=0.05,
    )
    topics_count = len({entry["topic"] for entry in entries})
    solved_xp = sum(chat_storage.load_solved_levels().values())
    open_err_cnt = len(chat_storage.load_mistakes(include_resolved=False))
    s1, s2 = st.columns(2)
    s1.metric("XP", solved_xp)
    s2.metric("Mistakes", open_err_cnt)
    st.caption(f"Rank: **{get_rank(solved_xp)}** · {len(entries)} notes · {topics_count} topics")
    if st.button("Clear chat history", use_container_width=True):
        st.session_state.chat_history = []
        chat_storage.clear_messages()
        st.rerun()
    if st.session_state.chat_history:
        st.download_button(
            "Download Study Notes (.md)",
            data=_export_study_notes(st.session_state.chat_history),
            file_name="pymentor_study_notes.md",
            mime="text/markdown",
            use_container_width=True,
        )

bot = PythonQABot(entries, threshold=threshold)

st.markdown(
    f"""
    <div class="hero-box">
      <div style="position:relative; margin-bottom:0.4rem;">
        <span class="chip chip-blue">{len(entries)} Notes · {topics_count} Topics</span>
        <span class="chip chip-green">Rank: {html.escape(get_rank(solved_xp))}</span>
        <span class="chip chip-slate">TF-IDF · SQLite · 6 Arcade Games</span>
      </div>
      <div class="hero-title">PyMentor — Personal Python Learning Assistant</div>
      <p class="hero-sub">Ask Python questions, flip 3D flashcards, debug errors safely, and level up across 6 Python Arcade mini-games.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if page == "Chat Tutor":
    if not st.session_state.chat_history:
        st.markdown("#### Suggested questions")
        cols = st.columns(2)
        for idx, sample in enumerate(SAMPLE_PROMPTS):
            if cols[idx % 2].button(sample, key=f"sample_{idx}", use_container_width=True):
                handle_question(sample, bot)
                st.rerun()

    for idx, message in enumerate(st.session_state.chat_history):
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                render_assistant_message(message, idx, bot)
            else:
                st.markdown(message["content"])

    if st.session_state.chat_history and st.session_state.chat_history[-1].get("topic"):
        last_msg = st.session_state.chat_history[-1]
        followups = [
            e["question"]
            for e in entries
            if e["topic"] == last_msg["topic"] and e["question"] != last_msg.get("matched_question")
        ][:2]
        if followups:
            st.caption("Related follow-ups:")
            fcols = st.columns(len(followups))
            for f_idx, fq in enumerate(followups):
                if fcols[f_idx].button(fq, key=f"followup_{len(st.session_state.chat_history)}_{f_idx}", use_container_width=True):
                    handle_question(fq, bot)
                    st.rerun()

    question = st.chat_input("Ask a Python question (e.g., How do decorators work?)")
    if question:
        handle_question(question, bot)
        st.rerun()

elif page == "Learn Python":
    c1, c2, c3 = st.columns([2, 1, 2])
    all_topics = ["All topics"] + sorted({entry["topic"] for entry in entries})
    default_idx = all_topics.index(st.session_state.learn_topic_filter) if st.session_state.learn_topic_filter in all_topics else 0
    selected_topic = c1.selectbox("Topic", all_topics, index=default_idx)
    selected_level = c2.selectbox("Difficulty", ["All", "beginner", "intermediate", "advanced"])
    search_query = c3.text_input("Search notes", placeholder="e.g., lambda, pandas, with...")

    filtered = [
        entry for entry in entries
        if (selected_topic == "All topics" or entry["topic"] == selected_topic)
        and (selected_level == "All" or entry["difficulty"] == selected_level)
        and (
            not search_query.strip()
            or search_query.strip().lower() in f"{entry['topic']} {entry['question']} {entry['answer']} {entry.get('example', '')}".lower()
        )
    ]

    view_mode = st.radio("View mode", ["3D Flashcards (hover to flip)", "Expandable Notes"], horizontal=True)
    st.caption(f"Showing {len(filtered)} of {len(entries)} notes")

    if view_mode.startswith("3D"):
        grid_cols = st.columns(2, gap="medium")
        for idx, entry in enumerate(filtered):
            diff = entry["difficulty"]
            level_chip = "chip-green" if diff == "beginner" else "chip-amber" if diff == "intermediate" else "chip-blue"
            snippet = html.escape((entry.get("example") or "").splitlines()[0][:65])
            card_html = f"""
            <div class="flash-wrap">
              <div class="flash-inner">
                <div class="flash-front">
                  <div>
                    <span class="chip chip-blue">{html.escape(entry['topic'])}</span>
                    <span class="chip {level_chip}">{html.escape(diff)}</span>
                  </div>
                  <div style="font-size:1rem; font-weight:700; color:#F8FAFC;">{html.escape(entry['question'])}</div>
                  <div style="font-size:0.78rem; color:#60A5FA;">Hover to flip ↻</div>
                </div>
                <div class="flash-back">
                  <div style="font-size:0.86rem; color:#E2E8F0;">{html.escape(entry['answer'][:220])}</div>
                  <div style="background:#0B1120; border-radius:6px; padding:0.45rem; font-family:monospace; font-size:0.78rem; color:#93C5FD; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{snippet}</div>
                </div>
              </div>
            </div>
            """
            grid_cols[idx % 2].markdown(card_html, unsafe_allow_html=True)
    else:
        for entry in filtered:
            with st.expander(f"{entry['question']} · {entry['topic']} ({entry['difficulty']})"):
                st.write(entry["answer"])
                if entry.get("example"):
                    st.code(entry["example"], language="python")
                if entry.get("practice"):
                    st.info(f"**Practice:** {entry['practice']}")

elif page == "Quiz (Adaptive)":
    quiz_stats = chat_storage.load_quiz_stats()
    open_mistakes = chat_storage.load_mistakes(include_resolved=False)
    recs = recommend_weak_topics(quiz_stats, open_mistakes)

    if recs:
        with st.container(border=True):
            st.markdown("#### Adaptive Topic Recommendations (Rule-Based)")
            for r in recs[:3]:
                st.caption(f"• **{r['topic']}** — {r['reason']}")
            if st.button(f"Practice Recommended Topic: {recs[0]['topic']}"):
                st.session_state.quiz_topic_filter = recs[0]["topic"]
                st.rerun()
            st.caption("Recommendations are computed from your quiz miss rate and unresolved Mistake Notebook items (no neural network is used).")

    q_col1, q_col2 = st.columns(2)
    quiz_topics = ["All topics"] + sorted({q["topic"] for q in QUIZ_QUESTIONS})
    t_idx = quiz_topics.index(st.session_state.quiz_topic_filter) if st.session_state.quiz_topic_filter in quiz_topics else 0
    topic_filter = q_col1.selectbox("Filter quiz by topic", quiz_topics, index=t_idx)
    st.session_state.quiz_topic_filter = topic_filter
    level_filter = q_col2.selectbox("Filter quiz by difficulty", ["All", "beginner", "intermediate", "advanced"])
    visible_qs = [
        q for q in QUIZ_QUESTIONS
        if (topic_filter == "All topics" or q["topic"] == topic_filter)
        and (level_filter == "All" or q["difficulty"] == level_filter)
    ]

    answered = sum(1 for q in visible_qs if q["id"] in st.session_state.quiz_answers)
    correct = sum(1 for q in visible_qs if st.session_state.quiz_answers.get(q["id"]) == q["answer"])
    m1, m2 = st.columns(2)
    m1.metric("Answered", f"{answered} / {len(visible_qs)}")
    m2.metric("Score", f"{correct} / {len(visible_qs)}")
    if visible_qs:
        st.progress(answered / len(visible_qs))

    for idx, q in enumerate(visible_qs, start=1):
        with st.container(border=True):
            st.markdown(f"**Q{idx}. {q['question']}**  `{q['topic']}` · `{q['difficulty']}`")
            saved = st.session_state.quiz_answers.get(q["id"])
            default_idx = q["options"].index(saved) if saved in q["options"] else None
            choice = st.radio("Options", q["options"], index=default_idx, key=f"q_{q['id']}", label_visibility="collapsed")
            if st.button("Check", key=f"chk_{q['id']}"):
                if choice is None:
                    st.warning("Select an option first.")
                else:
                    is_ok = choice == q["answer"]
                    st.session_state.quiz_answers[q["id"]] = choice
                    chat_storage.save_quiz_attempt(q["id"], q["topic"], q["difficulty"], is_ok)
                    if not is_ok:
                        chat_storage.save_mistake(
                            question=q["question"],
                            student_answer=choice,
                            correct_answer=q["answer"],
                            explanation=q["explanation"],
                            topic=q["topic"],
                            difficulty=q["difficulty"],
                        )
                    st.rerun()
            if saved is not None:
                if saved == q["answer"]:
                    st.success(f"Correct — {q['explanation']}")
                else:
                    st.error(f"Incorrect (Answer: `{q['answer']}`). {q['explanation']} — Saved to Mistake Notebook.")

elif page == "Coding Challenges":
    sub_daily, sub_quest, sub_ast = st.tabs(["Daily Challenges", "Code Quest (10 Levels)", "Syntax & Structure Analyzer"])

    with sub_daily:
        completed = chat_storage.load_completed_challenges()
        featured = get_featured_daily_challenge()
        st.metric("Daily Challenges Completed", f"{len(completed)} / {len(DAILY_CHALLENGES)}")
        st.info(f"**Today's Featured Challenge:** {featured['title']} ({featured['topic']} · {featured['difficulty']})")
        for ch in DAILY_CHALLENGES:
            done_tag = "✅ Completed" if ch["id"] in completed else "🎯 Open"
            with st.expander(f"{done_tag} · {ch['title']} ({ch['topic']} · {ch['difficulty']})"):
                st.write(ch["problem"])
                st.caption(f"Example input: {ch['example_input']}")
                st.code(ch["code"], language="python")
                if st.checkbox("Show hint", key=f"daily_hint_{ch['id']}"):
                    st.info(ch["hint"])
                pred = st.text_input("Predicted output", key=f"daily_in_{ch['id']}")
                if st.button("Verify Output", key=f"daily_btn_{ch['id']}"):
                    if pred.strip() == ch["expected_output"]:
                        chat_storage.save_daily_challenge(ch["id"])
                        st.success(f"Correct! {ch['explanation']}")
                        st.rerun()
                    else:
                        st.error(f"Expected `{ch['expected_output']}`. {ch['explanation']}")

    with sub_quest:
        solved_map = chat_storage.load_solved_levels()
        quest_xp = sum(solved_map.get(lvl["id"], 0) for lvl in GAME_LEVELS)
        quest_cleared = sum(1 for lvl in GAME_LEVELS if lvl["id"] in solved_map)
        max_xp = sum(lvl["xp"] for lvl in GAME_LEVELS)
        c1, c2, c3 = st.columns(3)
        c1.metric("Rank", get_rank(sum(solved_map.values())))
        c2.metric("Quest XP", f"{quest_xp} / {max_xp}")
        c3.metric("Levels Cleared", f"{quest_cleared} / {len(GAME_LEVELS)}")
        st.progress(min(1.0, quest_xp / max_xp) if max_xp else 0.0)

        sel_idx = st.selectbox(
            "Select challenge",
            range(len(GAME_LEVELS)),
            format_func=lambda i: f"{'✅ ' if GAME_LEVELS[i]['id'] in solved_map else '🎯 '}{GAME_LEVELS[i]['title']} (+{GAME_LEVELS[i]['xp']} XP)",
        )
        lvl = GAME_LEVELS[sel_idx]
        st.code(lvl["code"], language="python")
        st.write(lvl["question"])
        with st.expander("Hint"):
            st.info(lvl["hint"])
        ans = st.text_input("Exact printed output", key=f"quest_{lvl['id']}")
        if st.button("Check Answer", key=f"quest_btn_{lvl['id']}", type="primary"):
            out = evaluate_level(lvl, ans)
            if out["passed"]:
                if lvl["id"] not in solved_map:
                    chat_storage.save_game_solve(lvl["id"], lvl["xp"])
                st.success(f"Correct! +{lvl['xp']} XP — {out['explanation']}")
                st.rerun()
            else:
                st.error(f"Expected `{out['expected']}`. {out['explanation']}")

    with sub_ast:
        st.info("Arbitrary code execution is intentionally disabled (no OS sandbox). Use this AST analyzer to check syntax and code structure safely.")
        code_in = st.text_area("Paste Python code to inspect", height=180, value="def add(a, b):\n    return a + b\n")
        if st.button("Analyze Syntax"):
            res = analyze_python_code(code_in)
            if res["ok"]:
                s = res["summary"]
                st.success("Valid Python syntax (parsed via ast.parse).")
                st.write(f"Lines: {s['lines']} · Functions: {s['functions'] or 'None'} · Classes: {s['classes'] or 'None'} · Loops: {s['loops']}")
            else:
                st.error(res["error"])

elif page == "Mistake Notebook":
    st.subheader("Personal Mistake Notebook")
    all_mistakes = chat_storage.load_mistakes(include_resolved=True)
    if not all_mistakes:
        st.info("No mistakes recorded yet. Wrong answers in the Adaptive Quiz are saved here automatically for review.")
    else:
        f1, f2, f3 = st.columns(3)
        topics = ["All"] + sorted({m["topic"] for m in all_mistakes})
        t_filt = f1.selectbox("Filter by topic", topics)
        d_filt = f2.selectbox("Filter by difficulty", ["All", "beginner", "intermediate", "advanced"])
        show_resolved = f3.checkbox("Show resolved", value=False)

        visible = [
            m for m in all_mistakes
            if (t_filt == "All" or m["topic"] == t_filt)
            and (d_filt == "All" or m["difficulty"] == d_filt)
            and (show_resolved or not m["resolved"])
        ]
        st.caption(f"Showing {len(visible)} mistake(s)")
        for m in visible:
            with st.container(border=True):
                st.markdown(f"**{m['question']}**  `{m['topic']}` · `{m['difficulty']}` · _{m['created_at']}_")
                st.caption(f"Your previous answer: `{m['student_answer']}`")
                retry = st.text_input("Retry answer", key=f"retry_{m['id']}")
                b1, b2 = st.columns(2)
                if b1.button("Check Retry", key=f"retry_btn_{m['id']}"):
                    if retry.strip().lower() == m["correct_answer"].strip().lower():
                        chat_storage.mark_mistake_resolved(m["id"])
                        st.success(f"Correct! {m['explanation']}")
                        st.rerun()
                    else:
                        st.error(f"Expected `{m['correct_answer']}`. {m['explanation']}")
                if not m["resolved"] and b2.button("Mark Resolved", key=f"res_btn_{m['id']}"):
                    chat_storage.mark_mistake_resolved(m["id"])
                    st.rerun()

elif page == "Error Explainer":
    st.subheader("Python Error Explainer")
    st.caption("Paste a Python error traceback or snippet. Uses traceback pattern matching and safe `ast.parse` (never executes code).")
    err_input = st.text_area(
        "Paste error message or Python code",
        height=160,
        placeholder="e.g., Traceback (most recent call last): File 'main.py', line 4... KeyError: 'score'",
    )
    if st.button("Explain Error", type="primary"):
        try:
            diag = explain_python_error(err_input)
            with st.container(border=True):
                st.markdown(f"### {diag['error_type']}")
                st.write(f"**What it means:** {diag['meaning']}")
                st.write(f"**Common reason:** {diag['common_reason']}")
                st.write(f"**Location:** {diag['location']}")
                st.write(f"**Possible fix:** {diag['possible_fix']}")
                st.code(diag["example"], language="python")
        except ValueError as err:
            st.warning(str(err))

elif page == "Learning Roadmap":
    st.subheader("Python Learning Roadmap")
    quiz_stats = chat_storage.load_quiz_stats()
    open_mistakes = chat_storage.load_mistakes(include_resolved=False)
    mastery_map = compute_topic_mastery(quiz_stats, open_mistakes)
    completed_names: set[str] = set()
    for step in LEARNING_ROADMAP:
        info = mastery_map.get(step["kb_topic"], {"status": "Not Started", "accuracy": 0.0, "attempts": 0})
        if info["status"] == "Mastered":
            completed_names.add(step["name"])

    for step in LEARNING_ROADMAP:
        info = mastery_map.get(step["kb_topic"], {"status": "Not Started", "accuracy": 0.0, "attempts": 0})
        prereqs_ok = all(p in completed_names for p in step["prereqs"])
        prereqs = ", ".join(step["prereqs"]) if step["prereqs"] else "None"
        c1, c2 = st.columns([4, 1])
        with c1.container(border=True):
            badge = "✅ Mastered" if info["status"] == "Mastered" else "🟡 In Progress" if info["status"] == "In Progress" else "🔴 Needs Practice" if info["status"] == "Needs Practice" else "📘 Not Started"
            ready_note = "Ready" if prereqs_ok else f"Recommended after: {prereqs}"
            st.markdown(f"**Step {step['step']}: {step['name']}** ({step['level']}) — {badge}")
            st.caption(f"Prerequisites: {prereqs} ({ready_note}) · KB Topic: {step['kb_topic']}")
        if c2.button("Study", key=f"road_{step['step']}", use_container_width=True):
            st.session_state.learn_topic_filter = step["kb_topic"]
            st.session_state.pymentor_nav = "Learn Python"
            st.rerun()

elif page == "Progress Dashboard":
    st.subheader("Learning Analytics")
    quiz_stats = chat_storage.load_quiz_stats()
    open_mistakes = chat_storage.load_mistakes(include_resolved=False)
    solved_game = chat_storage.load_solved_levels()
    completed_daily = chat_storage.load_completed_challenges()

    total_q = len(quiz_stats)
    correct_q = sum(1 for r in quiz_stats if r["is_correct"])
    acc = (correct_q / total_q * 100) if total_q else 0.0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Quiz Accuracy", f"{acc:.0f}% ({correct_q}/{total_q})" if total_q else "No attempts")
    m2.metric("Topics Mastered", len({r["topic"] for r in quiz_stats if r["is_correct"]}))
    m3.metric("Open Mistakes", len(open_mistakes))
    m4.metric("Challenges Done", len(solved_game) + len(completed_daily))

    mastery_map = compute_topic_mastery(quiz_stats, open_mistakes)
    roadmap_topics = {step["kb_topic"] for step in LEARNING_ROADMAP}
    status_counts = {"Mastered": 0, "In Progress": 0, "Needs Practice": 0, "Not Started": 0}
    for topic in roadmap_topics:
        st_label = mastery_map.get(topic, {}).get("status", "Not Started")
        status_counts[st_label] = status_counts.get(st_label, 0) + 1

    ch1, ch2 = st.columns(2, gap="large")
    with ch1:
        st.markdown("#### Topic Mastery Breakdown")
        donut = go.Figure(
            data=[
                go.Pie(
                    labels=list(status_counts.keys()),
                    values=list(status_counts.values()),
                    hole=0.58,
                    marker=dict(colors=["#22C55E", "#3B82F6", "#F59E0B", "#334155"]),
                    textinfo="label+value",
                )
            ]
        )
        donut.update_layout(
            height=300,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#CBD5E1"),
            showlegend=False,
        )
        st.plotly_chart(donut, use_container_width=True)

    with ch2:
        st.markdown("#### Accuracy by Practiced Topic")
        if mastery_map:
            topics_list = list(mastery_map.keys())
            accs = [mastery_map[t]["accuracy"] for t in topics_list]
            bar = go.Figure(
                go.Bar(
                    x=accs,
                    y=topics_list,
                    orientation="h",
                    text=[f"{a:.0f}%" for a in accs],
                    textposition="auto",
                    marker=dict(color="#3B82F6"),
                )
            )
            bar.update_layout(
                height=300,
                margin=dict(l=10, r=15, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(15, 23, 42, 0.55)",
                font=dict(color="#CBD5E1"),
                xaxis=dict(range=[0, 105], title="Accuracy (%)"),
            )
            st.plotly_chart(bar, use_container_width=True)
        else:
            st.info("Answer a few questions in **Quiz (Adaptive)** to populate per-topic accuracy.")

    recs = recommend_weak_topics(quiz_stats, open_mistakes)
    if recs:
        st.markdown("#### Weak Topics to Revisit")
        for r in recs:
            st.warning(f"**{r['topic']}** — {r['reason']}")
    else:
        st.success("No weak topics flagged right now.")


elif page == "Python Arcade":
    st.subheader("Python Arcade — Mini-Games")
    st.caption("Play interactive Python games to earn XP, build streaks, and catch common bugs.")

    _arc_solved = chat_storage.load_solved_levels()
    _total_pw = sum(len(v) for v in PYWORDLE_LEVELS.values())
    ac1, ac2, ac3, ac4 = st.columns(4)
    ac1.metric("Bug Hunt", f"{sum(1 for x in BUG_HUNT_LEVELS if x['id'] in _arc_solved)} / {len(BUG_HUNT_LEVELS)}")
    ac2.metric("Scramble", f"{sum(1 for x in SCRAMBLE_PUZZLES if x['id'] in _arc_solved)} / {len(SCRAMBLE_PUZZLES)}")
    ac3.metric("Escape Room", f"{sum(1 for m in ESCAPE_MISSIONS.values() if m['id'] in _arc_solved)} / {len(ESCAPE_MISSIONS)}")
    ac4.metric("PyWordle", f"{sum(1 for w in sum(PYWORDLE_LEVELS.values(), []) if f'pywordle-{w}' in _arc_solved)} / {_total_pw}")

    tab_bug, tab_out, tab_scr, tab_blitz, tab_esc, tab_wordle = st.tabs([
        "Bug Hunt",
        "Output Arcade",
        "Code Scramble",
        "60s Syntax Blitz",
        "Escape Room",
        "PyWordle",
    ])

    with tab_bug:
        solved_map = chat_storage.load_solved_levels()
        bug_cleared = sum(1 for lv in BUG_HUNT_LEVELS if lv["id"] in solved_map)
        st.progress(min(1.0, bug_cleared / len(BUG_HUNT_LEVELS)))
        bh_diff = st.selectbox("Difficulty Level", ["All", "Beginner", "Intermediate", "Advanced"], key="bh_diff")
        bh_pool = [lv for lv in BUG_HUNT_LEVELS if bh_diff == "All" or lv["difficulty"] == bh_diff]
        bug_idx = st.selectbox(
            f"Choose Bug Hunt Level ({bug_cleared}/{len(BUG_HUNT_LEVELS)} cleared)",
            range(len(bh_pool)),
            format_func=lambda i: (
                f"{'✅ ' if bh_pool[i]['id'] in solved_map else '🐞 '}"
                f"{bh_pool[i]['title']} [{bh_pool[i]['difficulty']}] (+{bh_pool[i]['xp']} XP)"
            ),
            key="bughunt_select",
        )
        blvl = bh_pool[bug_idx]
        numbered = "\n".join(f"{idx}: {ln}" for idx, ln in enumerate(blvl["lines"], start=1))
        st.code(numbered, language="python")
        bc1, bc2 = st.columns([1, 2])
        picked_line = bc1.selectbox("Buggy line #", list(range(1, len(blvl["lines"]) + 1)), key=f"bh_line_{blvl['id']}")
        picked_fix = bc2.radio("Choose the right fix", blvl["options"], key=f"bh_fix_{blvl['id']}")
        if st.button("Squash Bug", key=f"bh_btn_{blvl['id']}", type="primary"):
            res = evaluate_bug_hunt(blvl, picked_line, picked_fix)
            if res["passed"]:
                if blvl["id"] not in solved_map:
                    chat_storage.save_game_solve(blvl["id"], blvl["xp"])
                st.success(f"Bug fixed! +{blvl['xp']} XP — {res['explanation']}")
                st.rerun()
            else:
                chat_storage.save_mistake(
                    question=f"Bug Hunt: {blvl['title']}",
                    student_answer=f"Line {picked_line}: {picked_fix}",
                    correct_answer=f"Line {blvl['bug_line']}: {blvl['correct_fix']}",
                    explanation=res["explanation"],
                    topic=blvl["topic"],
                    difficulty=blvl["difficulty"].lower(),
                )
                hint_parts = []
                if not res["line_ok"]:
                    hint_parts.append(f"check line {blvl['bug_line']}")
                if not res["fix_ok"]:
                    hint_parts.append("check the replacement syntax")
                st.error(f"Not quite ({', '.join(hint_parts)}). Saved to Mistake Notebook!")

    with tab_out:
        oa_levels = ["Level 1: Beginner", "Level 2: Intermediate", "Level 3: Advanced"]
        oa_level = st.selectbox("Select Arcade Level", oa_levels, key="oa_level_sel")
        if st.session_state.get("oa_active_level") != oa_level:
            st.session_state.oa_active_level = oa_level
            st.session_state.oa_idx = 0
            st.session_state.oa_lives = 3
            st.session_state.oa_streak = 0
            st.session_state.oa_score = 0

        oa_cards = [c for c in OUTPUT_ARCADE_CARDS if c["level"] == oa_level]
        m1, m2, m3 = st.columns(3)
        m1.metric("Lives", "❤️" * st.session_state.oa_lives or "💀 0")
        m2.metric("Streak", f"🔥 {st.session_state.oa_streak}")
        m3.metric("Arcade Score", st.session_state.oa_score)

        if st.session_state.oa_lives <= 0:
            st.error(f"Game Over on {oa_level}! Final Score: {st.session_state.oa_score}")
            if st.button("Restart Output Arcade", key="oa_restart"):
                st.session_state.oa_idx = 0
                st.session_state.oa_lives = 3
                st.session_state.oa_streak = 0
                st.session_state.oa_score = 0
                st.rerun()
        else:
            card = oa_cards[st.session_state.oa_idx % len(oa_cards)]
            st.markdown(f"**{oa_level} · Round {st.session_state.oa_idx + 1}: {card['title']}**")
            st.code(card["code"], language="python")
            oa_pick = st.radio("Predicted output", card["options"], key=f"oa_opt_{oa_level}_{st.session_state.oa_idx}")
            if st.button("Lock Output", key="oa_submit", type="primary"):
                if oa_pick == card["answer"]:
                    st.session_state.oa_streak += 1
                    gained = 25 * st.session_state.oa_streak
                    st.session_state.oa_score += gained
                    chat_storage.save_game_solve(f"output-arcade-{card['id']}", 25)
                    st.session_state.oa_idx += 1
                    st.success(f"Correct! +{gained} pts (Streak {st.session_state.oa_streak}) — {card['explanation']}")
                    st.rerun()
                else:
                    st.session_state.oa_lives -= 1
                    st.session_state.oa_streak = 0
                    st.error(f"Wrong! Output is `{card['answer']}`. {card['explanation']}")

    with tab_scr:
        solved_map = chat_storage.load_solved_levels()
        scr_cleared = sum(1 for p in SCRAMBLE_PUZZLES if p["id"] in solved_map)
        st.progress(min(1.0, scr_cleared / len(SCRAMBLE_PUZZLES)))
        scr_diff = st.selectbox("Difficulty Level", ["All", "Beginner", "Intermediate", "Advanced"], key="scr_diff")
        scr_pool = [p for p in SCRAMBLE_PUZZLES if scr_diff == "All" or p["difficulty"] == scr_diff]
        scr_idx = st.selectbox(
            f"Choose Scramble Level ({scr_cleared}/{len(SCRAMBLE_PUZZLES)} cleared)",
            range(len(scr_pool)),
            format_func=lambda i: (
                f"{'✅ ' if scr_pool[i]['id'] in solved_map else '🧩 '}"
                f"{scr_pool[i]['title']} [{scr_pool[i]['difficulty']}] (+{scr_pool[i]['xp']} XP)"
            ),
            key="scr_select",
        )
        puzzle = scr_pool[scr_idx]
        st.write(puzzle["goal"])
        state_key = f"scr_order_{puzzle['id']}"
        if state_key not in st.session_state:
            st.session_state[state_key] = list(puzzle["shuffled_lines"])

        lines_now = st.session_state[state_key]
        for idx, line_txt in enumerate(lines_now):
            r1, r2, r3 = st.columns([8, 1, 1])
            r1.code(line_txt, language="python")
            if r2.button("⬆️", key=f"{state_key}_up_{idx}", disabled=(idx == 0)):
                lines_now[idx - 1], lines_now[idx] = lines_now[idx], lines_now[idx - 1]
                st.rerun()
            if r3.button("⬇️", key=f"{state_key}_dn_{idx}", disabled=(idx == len(lines_now) - 1)):
                lines_now[idx + 1], lines_now[idx] = lines_now[idx], lines_now[idx + 1]
                st.rerun()

        b1, b2 = st.columns(2)
        if b1.button("Check Order", key=f"{state_key}_chk", type="primary"):
            if evaluate_scramble(puzzle, lines_now):
                if puzzle["id"] not in solved_map:
                    chat_storage.save_game_solve(puzzle["id"], puzzle["xp"])
                st.success(f"Clean logic! +{puzzle['xp']} XP")
                st.rerun()
            else:
                st.error("Order or indentation isn't quite right yet — keep swapping lines!")
        if b2.button("Reset Lines", key=f"{state_key}_rst"):
            st.session_state[state_key] = list(puzzle["shuffled_lines"])
            st.rerun()

    with tab_blitz:
        blitz_levels = ["Level 1: Beginner", "Level 2: Intermediate", "Level 3: Advanced"]
        blitz_level = st.selectbox("Select Blitz Level", blitz_levels, key="blitz_level_sel")
        blitz_pool = [c for c in BLITZ_CARDS if c["level"] == blitz_level]

        if st.session_state.get("blitz_active_level") != blitz_level:
            st.session_state.blitz_active_level = blitz_level
            st.session_state.blitz_start = None
            st.session_state.blitz_idx = 0
            st.session_state.blitz_hits = 0

        if st.session_state.blitz_start is None:
            st.write(f"Answer as many **{blitz_level}** syntax blanks as you can in **60 seconds**!")
            if st.button("Start 60s Blitz", key="blitz_go", type="primary"):
                st.session_state.blitz_start = time.time()
                st.session_state.blitz_idx = 0
                st.session_state.blitz_hits = 0
                st.rerun()
        else:
            elapsed = time.time() - st.session_state.blitz_start
            remaining = max(0, int(60 - elapsed))
            bc1, bc2 = st.columns(2)
            bc1.metric("Time Left", f"{remaining}s")
            bc2.metric("Solved This Run", st.session_state.blitz_hits)

            if remaining <= 0:
                xp_earned = st.session_state.blitz_hits * 15
                if xp_earned > 0:
                    chat_storage.save_game_solve(f"blitz-{blitz_level}-{st.session_state.blitz_hits}", xp_earned)
                st.success(f"Time's up on {blitz_level}! You solved {st.session_state.blitz_hits} blanks (+{xp_earned} XP).")
                if st.button("Play Again", key="blitz_again"):
                    st.session_state.blitz_start = time.time()
                    st.session_state.blitz_idx = 0
                    st.session_state.blitz_hits = 0
                    st.rerun()
            else:
                bcard = blitz_pool[st.session_state.blitz_idx % len(blitz_pool)]
                st.markdown(f"#### {bcard['prompt']}")
                with st.form(key=f"blitz_form_{blitz_level}_{st.session_state.blitz_idx}"):
                    b_ans = st.text_input("Missing syntax", key=f"blitz_in_{blitz_level}_{st.session_state.blitz_idx}")
                    submitted = st.form_submit_button("Submit")
                if submitted:
                    if b_ans.strip() == bcard["answer"]:
                        st.session_state.blitz_hits += 1
                        st.session_state.blitz_idx += 1
                        st.rerun()
                    else:
                        st.warning(f"Expected `{bcard['answer']}` — moving to next card.")
                        st.session_state.blitz_idx += 1
                        st.rerun()

    with tab_esc:
        esc_names = list(ESCAPE_MISSIONS.keys())
        esc_mission_name = st.selectbox("Select Escape Mission Level", esc_names, key="esc_mission_sel")
        mission = ESCAPE_MISSIONS[esc_mission_name]
        stages = mission["stages"]
        esc_state_key = f"esc_stage_{mission['id']}"
        if esc_state_key not in st.session_state:
            st.session_state[esc_state_key] = 0

        cur_stage = st.session_state[esc_state_key]
        st.progress(min(1.0, cur_stage / len(stages)))
        if cur_stage >= len(stages):
            chat_storage.save_game_solve(mission["id"], mission["xp"])
            st.success(f"🎉 You cleared **{esc_mission_name}**! (+{mission['xp']} XP)")
            if st.button("Replay Mission", key=f"esc_replay_{mission['id']}"):
                st.session_state[esc_state_key] = 0
                st.rerun()
        else:
            stg = stages[cur_stage]
            st.markdown(f"### {stg['door']} ({stg['stage']} / {len(stages)})")
            st.info(stg["story"])
            st.write(stg["question"])
            esc_pick = st.radio("Unlock with", stg["options"], key=f"esc_pick_{mission['id']}_{stg['stage']}")
            if st.button("Unlock Door", key=f"esc_btn_{mission['id']}_{stg['stage']}", type="primary"):
                if esc_pick == stg["answer"]:
                    st.session_state[esc_state_key] += 1
                    st.success(f"Unlocked! {stg['explanation']}")
                    st.rerun()
                else:
                    st.error("Access denied! Check the Python logic and try again.")

    with tab_wordle:
        pw_level = st.selectbox("Select PyWordle Level", list(PYWORDLE_LEVELS.keys()), key="pw_level_sel")
        pw_pool = PYWORDLE_LEVELS[pw_level]
        if st.session_state.get("pw_word") not in pw_pool:
            st.session_state.pw_word = pw_pool[0]
            st.session_state.pw_guesses = []

        st.write(f"Guess the **5-letter Python keyword/builtin** in **{pw_level}** (up to 6 tries).")
        word_pick = st.selectbox("Select puzzle word", pw_pool, index=pw_pool.index(st.session_state.pw_word), key="pw_sel")
        if word_pick != st.session_state.pw_word:
            st.session_state.pw_word = word_pick
            st.session_state.pw_guesses = []
            st.rerun()

        won = st.session_state.pw_word in st.session_state.pw_guesses
        for g in st.session_state.pw_guesses:
            scored = score_pywordle_guess(st.session_state.pw_word, g)
            badges = []
            for ch, status in scored:
                bg = "#16a34a" if status == "green" else ("#ca8a04" if status == "yellow" else "#334155")
                badges.append(
                    f"<span style='display:inline-block;width:36px;height:36px;line-height:36px;"
                    f"text-align:center;margin:2px;border-radius:6px;background:{bg};"
                    f"color:#fff;font-weight:700;'>{html.escape(ch)}</span>"
                )
            st.markdown("".join(badges), unsafe_allow_html=True)

        if won:
            chat_storage.save_game_solve(f"pywordle-{st.session_state.pw_word}", 40)
            st.success(f"Solved `{st.session_state.pw_word}`! (+40 XP)")
        elif len(st.session_state.pw_guesses) >= 6:
            st.error(f"Out of tries! The keyword was `{st.session_state.pw_word}`.")
        else:
            with st.form("pywordle_form"):
                pw_in = st.text_input("5-letter Python word", max_chars=5)
                pw_sub = st.form_submit_button("Guess")
            if pw_sub:
                cleaned = pw_in.strip().upper()
                if len(cleaned) != 5 or not cleaned.isalpha():
                    st.warning("Enter a valid 5-letter word.")
                else:
                    st.session_state.pw_guesses.append(cleaned)
                    st.rerun()
