import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import os, sys
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.dirname(__file__))
from core import data_store as ds
from core import ai_engine as ai

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="MindBloom · Wellness",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Light Theme CSS ───────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background-color: #f0f7f0 !important;
    color: #1a3a1a !important;
}

[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #d4e8d4 !important;
}

/* ── Section titles ── */
.section-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.3rem;
    color: #2d6a2d;
    margin-bottom: 4px;
    font-weight: 600;
}

.section-sub {
    color: #5a8a5a;
    font-size: 0.9rem;
    margin-bottom: 16px;
}

/* ── KPI metric block ── */
.metric-block {
    background: #ffffff;
    border: 1px solid #d4e8d4;
    border-radius: 16px;
    padding: 24px 16px;
    text-align: center;
    box-shadow: 0 2px 8px rgba(45,106,45,0.08);
}

.metric-value {
    font-family: 'DM Serif Display', serif;
    font-size: 2rem;
    color: #2d6a2d;
    font-weight: 700;
}

.metric-label {
    font-size: 0.72rem;
    color: #5a8a5a;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 4px;
}

/* ── Insight box ── */
.insight-box {
    background: #e8f5e8;
    border-left: 4px solid #2d6a2d;
    border-radius: 10px;
    padding: 14px 18px;
    color: #1a3a1a;
    font-size: 0.93rem;
    line-height: 1.7;
    margin-top: 8px;
}

/* ── Journal entry card ── */
.journal-entry {
    background: #ffffff;
    border: 1px solid #d4e8d4;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
    box-shadow: 0 1px 4px rgba(45,106,45,0.06);
}

.journal-date {
    font-size: 0.75rem;
    color: #5a8a5a;
    margin-bottom: 4px;
}

.journal-title {
    font-weight: 600;
    color: #1a3a1a;
    font-size: 0.95rem;
}

/* ── Sentiment badges ── */
.badge-positive {
    background: #d4edda;
    color: #1a5c2a;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.75rem;
    font-weight: 600;
}

.badge-negative {
    background: #fde8e8;
    color: #8b1a1a;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.75rem;
    font-weight: 600;
}

.badge-neutral {
    background: #fff3cd;
    color: #6b4c00;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.75rem;
    font-weight: 600;
}

/* ── Buttons ── */
[data-testid="stButton"] > button {
    background: #2d6a2d !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}

[data-testid="stButton"] > button:hover {
    background: #1a5c1a !important;
}

/* ── Inputs ── */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: #ffffff !important;
    color: #1a3a1a !important;
    border: 1px solid #c4d9c4 !important;
    border-radius: 8px !important;
}

/* ── Expander ── */
[data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #d4e8d4 !important;
    border-radius: 12px !important;
}

/* ── Radio ── */
[data-testid="stRadio"] label {
    color: #1a3a1a !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #f0f7f0; }
::-webkit-scrollbar-thumb { background: #a8d4a8; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ── Chart colors for light theme ──────────────────────────────────────────────
CHART_BG   = "#ffffff"
CHART_FONT = "#1a3a1a"
CHART_GRID = "#e0ede0"
LINE_COLOR = "#2d6a2d"
FILL_COLOR = "rgba(45,106,45,0.08)"

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌿 MindBloom")
    st.markdown("<p style='color:#5a8a5a;font-size:0.82rem;margin-top:-10px;'>Your Mental Wellness Companion</p>", unsafe_allow_html=True)
    st.markdown("---")

    page = st.radio(
        "Navigate",
        ["🏠  Home", "😊  Mood Tracker", "📓  Journal", "📈  Progress"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("<p style='color:#5a8a5a;font-size:0.78rem;'>🔑 Groq API Key</p>", unsafe_allow_html=True)
    env_key = os.getenv("GROQ_API_KEY", "")
    api_key = st.text_input(
        "Groq API Key",
        value=env_key,
        type="password",
        placeholder="gsk_...",
        label_visibility="collapsed"
    )
    if api_key:
        source = "from .env ✓" if api_key == env_key and env_key else "manual ✓"
        st.markdown(f"<p style='color:#2d6a2d;font-size:0.78rem;'>✓ API key loaded ({source})</p>", unsafe_allow_html=True)
    else:
        st.markdown("<p style='color:#b07d00;font-size:0.78rem;'>⚠ Add key for AI insights</p>", unsafe_allow_html=True)

    # ── User Name ─────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("<p style='color:#5a8a5a;font-size:0.78rem;'>👤 Your Name</p>", unsafe_allow_html=True)
    if "user_name" not in st.session_state:
        st.session_state.user_name = ""

    user_name_input = st.text_input(
        "Your Name",
        value=st.session_state.user_name,
        placeholder="Enter your name…",
        label_visibility="collapsed"
    )
    if user_name_input:
        st.session_state.user_name = user_name_input

    st.markdown("---")
    streak = ds.get_streak()
    st.markdown(f"""
    <div style='text-align:center'>
        <div style='font-size:2rem'>🔥</div>
        <div style='font-family:DM Serif Display,serif;font-size:1.8rem;color:#2d6a2d'>{streak}</div>
        <div style='color:#5a8a5a;font-size:0.78rem;text-transform:uppercase;letter-spacing:.06em'>Day Streak</div>
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# PAGE: HOME
# ════════════════════════════════════════════════════════════════════════════
def page_home():
    display_name = st.session_state.get("user_name") or "Friend"
    today = datetime.now().strftime("%A, %B %d")
    st.markdown(f"""
    <div style='margin-bottom:8px'>
        <div style='color:#5a8a5a;font-size:0.85rem;text-transform:uppercase;letter-spacing:.1em'>{today}</div>
        <div style='font-family:DM Serif Display,serif;font-size:2.4rem;color:#1a3a1a;line-height:1.1'>
            Good {_time_greeting()}, <span style='color:#2d6a2d'>{display_name}</span> 🌿
        </div>
        <div style='color:#5a8a5a;font-size:0.95rem;margin-top:4px'>Here's your wellness snapshot for today.</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    moods     = ds.get_moods()
    journals  = ds.get_journals()
    progress  = ds.get_progress()
    today_str = datetime.now().strftime("%Y-%m-%d")

    # ── Top KPI row ──────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        avg = round(sum(m["score"] for m in moods[-7:]) / len(moods[-7:]), 1) if moods else "—"
        _kpi("Avg Mood (7d)", f"{avg}/10" if avg != "—" else "—", "😊")
    with c2:
        _kpi("Journal Entries", len(journals), "📓")
    with c3:
        today_prog = next((p for p in progress if p["date"] == today_str), None)
        score = today_prog["wellness_score"] if today_prog else "—"
        _kpi("Wellness Score", f"{score}/100" if score != "—" else "—", "💚")
    with c4:
        _kpi("Day Streak", f"{streak} days", "🔥")

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("<div class='section-title'>Mood Trend</div>", unsafe_allow_html=True)
        if len(moods) >= 2:
            df = pd.DataFrame(moods[-14:])
            df["label"] = df["date"] + " " + df["time"]
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df["label"], y=df["score"],
                mode="lines+markers",
                line=dict(color=LINE_COLOR, width=2.5),
                marker=dict(size=8, color=LINE_COLOR),
                fill="tozeroy",
                fillcolor=FILL_COLOR
            ))
            fig.update_layout(
                plot_bgcolor=CHART_BG, paper_bgcolor=CHART_BG,
                font=dict(color=CHART_FONT, family="DM Sans"),
                xaxis=dict(showgrid=False, tickangle=-30, tickfont=dict(size=10)),
                yaxis=dict(showgrid=True, gridcolor=CHART_GRID, range=[0, 10]),
                margin=dict(l=0, r=0, t=10, b=0), height=240
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            _empty_state("No mood data yet", "Log your first mood in the Mood Tracker →")

    with col2:
        st.markdown("<div class='section-title'>Recent Journal</div>", unsafe_allow_html=True)
        if journals:
            for j in reversed(journals[-3:]):
                badge = _sentiment_badge(j.get("sentiment", "Neutral"))
                st.markdown(f"""
                <div class='journal-entry'>
                    <div class='journal-date'>{j['date']} · {j['time']}</div>
                    <div class='journal-title'>{j['title']}</div>
                    {badge}
                </div>
                """, unsafe_allow_html=True)
        else:
            _empty_state("No journals yet", "Write your first entry →")

    # ── AI Mood Pattern ───────────────────────────────────────────────────────
    if api_key and moods:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>🤖 AI Mood Intelligence</div>", unsafe_allow_html=True)
        with st.spinner("Analyzing your mood patterns…"):
            pattern = ai.analyze_mood_pattern(api_key, moods)
        st.markdown(f"<div class='insight-box'>{pattern}</div>", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# PAGE: MOOD TRACKER
# ════════════════════════════════════════════════════════════════════════════
def page_mood():
    st.markdown("<div class='section-title'>😊 Mood Tracker</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>How are you feeling right now?</div>", unsafe_allow_html=True)

    EMOJIS = {"😢 Sad": "😢", "😟 Anxious": "😟", "😐 Neutral": "😐",
              "🙂 Good": "🙂", "😊 Happy": "😊", "🤩 Amazing": "🤩"}
    TAGS = ["Work", "Family", "Health", "Sleep", "Exercise", "Social", "Finance", "Hobby"]

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("**Rate your mood (1–10)**")
        score = st.slider("", 1, 10, 6, label_visibility="collapsed")
        color = "#c0392b" if score <= 3 else "#b07d00" if score <= 6 else "#2d6a2d"
        st.markdown(f"""
        <div style='text-align:center;padding:16px 0'>
            <div style='font-family:DM Serif Display,serif;font-size:4rem;color:{color}'>{score}</div>
            <div style='color:#5a8a5a;font-size:0.85rem'>out of 10</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("**Pick an emoji**")
        emoji_choice = st.selectbox("", list(EMOJIS.keys()), label_visibility="collapsed")
        st.markdown(f"<div style='font-size:4rem;text-align:center;padding:12px 0'>{EMOJIS[emoji_choice]}</div>", unsafe_allow_html=True)

    note = st.text_area("What's on your mind? *(optional)*", placeholder="A brief note about how you're feeling…", height=100)

    st.markdown("**Tags** *(optional)*")
    selected_tags = st.multiselect("", TAGS, label_visibility="collapsed")

    if st.button("💾  Save Mood Entry", use_container_width=True):
        ds.save_mood(score, EMOJIS[emoji_choice], note, selected_tags)
        st.success("✓ Mood logged successfully!")
        st.balloons()

    # ── History ───────────────────────────────────────────────────────────────
    moods = ds.get_moods()
    if moods:
        st.markdown("<br>")
        st.markdown("<div class='section-title'>Mood History</div>", unsafe_allow_html=True)

        df = pd.DataFrame(moods)
        df["date"] = pd.to_datetime(df["date"])
        daily = df.groupby("date")["score"].mean().reset_index()

        fig = px.bar(daily, x="date", y="score",
                     color="score", color_continuous_scale=["#e74c3c", "#f39c12", "#2d6a2d"],
                     range_color=[1, 10])
        fig.update_layout(
            plot_bgcolor=CHART_BG, paper_bgcolor=CHART_BG,
            font=dict(color=CHART_FONT), coloraxis_showscale=False,
            xaxis_title="", yaxis_title="Avg Score",
            margin=dict(l=0, r=0, t=10, b=0), height=220
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("**Recent Entries**")
        recent = pd.DataFrame(reversed(moods[-10:])).rename(columns={
            "date": "Date", "time": "Time", "score": "Score",
            "emoji": "Emoji", "note": "Note"
        })[["Date", "Time", "Emoji", "Score", "Note"]]
        st.dataframe(recent, use_container_width=True, hide_index=True)

        if api_key:
            st.markdown("<br>")
            with st.spinner("Generating mood insights…"):
                pattern = ai.analyze_mood_pattern(api_key, moods)
            st.markdown(f"<div class='insight-box'>🤖 {pattern}</div>", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# PAGE: JOURNAL
# ════════════════════════════════════════════════════════════════════════════
def page_journal():
    st.markdown("<div class='section-title'>📓 Mindful Journal</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Write freely — AI will surface insights when you save.</div>", unsafe_allow_html=True)

    title   = st.text_input("Entry title", placeholder="What's today about?")
    content = st.text_area("Your thoughts…", placeholder="Write anything — feelings, events, gratitude, worries…", height=200)

    if st.button("✨  Save & Analyse", use_container_width=True):
        if not content.strip():
            st.warning("Please write something before saving.")
        else:
            if api_key:
                with st.spinner("Analysing your entry…"):
                    result = ai.analyze_journal(api_key, content)
                insight   = result.get("insight", "")
                sentiment = result.get("sentiment", "Neutral")
                affirm    = result.get("affirmation", "")
            else:
                insight = affirm = ""
                sentiment = "Neutral"

            ds.save_journal(title or "Untitled", content, insight, sentiment)
            st.success("✓ Journal entry saved!")

            if insight:
                st.markdown(f"<div class='insight-box'>🤖 <strong>Insight:</strong> {insight}</div>", unsafe_allow_html=True)
            if affirm:
                st.markdown(f"""
                <div style='background:#e8f5e8;border:1px solid #a8d4a8;border-radius:12px;
                    padding:14px 20px;color:#2d6a2d;font-size:0.95rem;margin-top:8px'>
                    💚 {affirm}
                </div>
                """, unsafe_allow_html=True)

    journals = ds.get_journals()
    if journals:
        st.markdown("<br>")
        st.markdown("<div class='section-title'>Past Entries</div>", unsafe_allow_html=True)
        for j in reversed(journals):
            badge = _sentiment_badge(j.get("sentiment", "Neutral"))
            with st.expander(f"📅 {j['date']}  ·  {j['title']}"):
                st.markdown(badge, unsafe_allow_html=True)
                st.markdown(f"<p style='color:#1a3a1a;line-height:1.7'>{j['content']}</p>", unsafe_allow_html=True)
                if j.get("insight"):
                    st.markdown(f"<div class='insight-box'>🤖 {j['insight']}</div>", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# PAGE: PROGRESS
# ════════════════════════════════════════════════════════════════════════════
def page_progress():
    st.markdown("<div class='section-title'>📈 Daily Progress</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Track healthy habits and see your wellness score grow.</div>", unsafe_allow_html=True)

    with st.expander("✏️  Log Today's Habits", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            water = st.slider("💧 Water glasses", 0, 12, 6)
            sleep = st.slider("😴 Sleep hours", 0.0, 12.0, 7.0, step=0.5)
        with c2:
            exercise   = st.checkbox("🏃 Exercise / movement")
            meditation = st.checkbox("🧘 Meditation / mindfulness")
        gratitude = st.text_input("🙏 One thing you're grateful for today", placeholder="e.g. A warm coffee this morning…")

        if st.button("💾  Save Progress", use_container_width=True):
            ds.save_progress(water, sleep, exercise, meditation, gratitude)
            score = ds._calc_score(water, sleep, exercise, meditation)
            st.success(f"✓ Progress saved! Wellness score: **{score}/100**")
            if api_key:
                tip = ai.get_wellness_tip(api_key, score)
                st.markdown(f"<div class='insight-box'>💡 {tip}</div>", unsafe_allow_html=True)

    progress = ds.get_progress()
    if len(progress) >= 2:
        df = pd.DataFrame(progress)
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date")

        st.markdown("<br>")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Wellness Score Over Time**")
            fig = go.Figure(go.Scatter(
                x=df["date"], y=df["wellness_score"],
                mode="lines+markers",
                line=dict(color=LINE_COLOR, width=2.5),
                marker=dict(size=8), fill="tozeroy",
                fillcolor=FILL_COLOR
            ))
            fig.update_layout(**_chart_layout(height=220))
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("**Sleep & Water Trend**")
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(x=df["date"], y=df["sleep_hours"],
                                  name="Sleep hrs", marker_color="#5c7cfa"))
            fig2.add_trace(go.Bar(x=df["date"], y=df["water_glasses"],
                                  name="Water 💧", marker_color="#22b8cf"))
            fig2.update_layout(**_chart_layout(height=220, barmode="group"))
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("**Habit Completion Rate (all time)**")
        exercise_pct   = round(df["exercise"].mean()  * 100)
        meditation_pct = round(df["meditation"].mean() * 100)
        water_pct      = round((df["water_glasses"] / 8).clip(upper=1).mean() * 100)
        sleep_pct      = round((df["sleep_hours"]   / 8).clip(upper=1).mean() * 100)

        fig3 = go.Figure()
        categories = ["Exercise", "Meditation", "Water Goal", "Sleep Goal"]
        values     = [exercise_pct, meditation_pct, water_pct, sleep_pct]
        colors     = ["#2d6a2d", "#5c7cfa", "#22b8cf", "#f39c12"]

        for cat, val, col in zip(categories, values, colors):
            fig3.add_trace(go.Bar(x=[cat], y=[val], marker_color=col, showlegend=False,
                                  text=[f"{val}%"], textposition="outside",
                                  textfont=dict(color=col, size=14)))
        fig3.update_layout(**_chart_layout(height=240, yrange=[0, 120]))
        st.plotly_chart(fig3, use_container_width=True)

        grat = df[df["gratitude"].str.strip() != ""][["date", "gratitude"]].tail(5)
        if not grat.empty:
            st.markdown("**Recent Gratitude Log 🙏**")
            for _, row in grat.iterrows():
                st.markdown(f"""
                <div class='insight-box' style='border-left-color:#f39c12'>
                    <span style='color:#5a8a5a;font-size:0.78rem'>{row['date'].strftime('%b %d')}</span><br>
                    {row['gratitude']}
                </div>
                """, unsafe_allow_html=True)
    else:
        _empty_state("No progress data yet", "Log at least 2 days of habits to see charts.")


# ── Helpers ───────────────────────────────────────────────────────────────────
def _kpi(label, value, icon):
    st.markdown(f"""
    <div class='metric-block'>
        <div style='font-size:1.5rem'>{icon}</div>
        <div class='metric-value'>{value}</div>
        <div class='metric-label'>{label}</div>
    </div>
    """, unsafe_allow_html=True)


def _sentiment_badge(sentiment: str) -> str:
    cls = {"Positive": "badge-positive", "Negative": "badge-negative"}.get(sentiment, "badge-neutral")
    return f"<span class='{cls}'>{sentiment}</span>"


def _empty_state(title: str, sub: str):
    st.markdown(f"""
    <div style='text-align:center;padding:40px 20px;color:#5a8a5a'>
        <div style='font-size:2.5rem'>🌱</div>
        <div style='font-weight:600;margin:8px 0 4px;color:#1a3a1a'>{title}</div>
        <div style='font-size:0.85rem'>{sub}</div>
    </div>
    """, unsafe_allow_html=True)


def _chart_layout(height=240, barmode=None, yrange=None):
    layout = dict(
        plot_bgcolor=CHART_BG, paper_bgcolor=CHART_BG,
        font=dict(color=CHART_FONT, family="DM Sans"),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor=CHART_GRID),
        margin=dict(l=0, r=0, t=10, b=0),
        height=height, legend=dict(orientation="h", y=1.1)
    )
    if barmode:
        layout["barmode"] = barmode
    if yrange:
        layout["yaxis"]["range"] = yrange
    return layout


def _time_greeting():
    h = datetime.now().hour
    return "morning" if h < 12 else "afternoon" if h < 17 else "evening"


# ── Router ────────────────────────────────────────────────────────────────────
if   "Home"     in page: page_home()
elif "Mood"     in page: page_mood()
elif "Journal"  in page: page_journal()
elif "Progress" in page: page_progress()