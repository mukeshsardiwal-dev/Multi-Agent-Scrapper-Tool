import streamlit as st
import time
from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Research Pipeline",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=DM+Mono:wght@300;400;500&family=Geist:wght@300;400;500;600&display=swap');

:root {
    --bg:        #0c0c0f;
    --surface:   #13131a;
    --border:    #1f1f2e;
    --accent:    #6c63ff;
    --accent2:   #ff6584;
    --gold:      #f5c842;
    --text:      #e8e8f0;
    --muted:     #6b6b80;
    --search:    #1a2a1a;
    --reader:    #1a1a2a;
    --writer:    #2a1a1a;
    --critic:    #1a2a2a;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text);
    font-family: 'Geist', sans-serif;
}

[data-testid="stAppViewContainer"] {
    background: radial-gradient(ellipse 80% 60% at 50% -10%, #1a1030 0%, var(--bg) 60%) !important;
}

/* ── Hide streamlit chrome ── */
#MainMenu, header, footer { display: none !important; }
[data-testid="stSidebar"] { display: none; }

/* ── Hero ── */
.hero {
    text-align: center;
    padding: 3.5rem 0 2.5rem;
}
.hero-eyebrow {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.25em;
    color: var(--accent);
    text-transform: uppercase;
    margin-bottom: 1rem;
}
.hero-title {
    font-family: 'Instrument Serif', serif;
    font-size: clamp(2.6rem, 5vw, 4.2rem);
    font-weight: 400;
    line-height: 1.1;
    color: var(--text);
    margin: 0 0 0.5rem;
}
.hero-title em {
    font-style: italic;
    color: var(--accent);
}
.hero-sub {
    font-size: 0.95rem;
    color: var(--muted);
    max-width: 480px;
    margin: 0 auto;
    line-height: 1.6;
}

/* ── Input card ── */
.input-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2rem 2.2rem;
    max-width: 720px;
    margin: 0 auto 2rem;
}

/* ── Streamlit input overrides ── */
[data-testid="stTextInput"] input {
    background: #0c0c0f !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-family: 'Geist', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
    transition: border-color 0.2s;
}
[data-testid="stTextInput"] input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(108,99,255,0.15) !important;
}
[data-testid="stTextInput"] label {
    color: var(--muted) !important;
    font-size: 0.8rem !important;
    font-family: 'DM Mono', monospace !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}

/* ── Button ── */
[data-testid="stButton"] > button {
    background: var(--accent) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Geist', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
    padding: 0.65rem 2.2rem !important;
    cursor: pointer !important;
    transition: background 0.2s, transform 0.1s !important;
    width: 100%;
}
[data-testid="stButton"] > button:hover {
    background: #7b74ff !important;
    transform: translateY(-1px) !important;
}

/* ── Stage cards ── */
.stage-wrap {
    max-width: 900px;
    margin: 0 auto 1.2rem;
}
.stage-card {
    border-radius: 14px;
    border: 1px solid var(--border);
    overflow: hidden;
    transition: border-color 0.3s;
}
.stage-card.active { border-color: var(--accent); }
.stage-card.done   { border-color: #2d4a2d; }

.stage-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 1rem 1.4rem;
    font-size: 0.85rem;
    font-family: 'DM Mono', monospace;
    letter-spacing: 0.05em;
    border-bottom: 1px solid var(--border);
}
.stage-header.search  { background: var(--search); }
.stage-header.reader  { background: var(--reader); }
.stage-header.writer  { background: var(--writer); }
.stage-header.critic  { background: var(--critic); }

.badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.2rem 0.7rem;
    border-radius: 999px;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.05em;
}
.badge-waiting  { background: #1f1f2e; color: var(--muted); }
.badge-running  { background: rgba(108,99,255,0.15); color: var(--accent); }
.badge-done     { background: rgba(50,200,100,0.12); color: #4caf70; }

.pulse {
    display: inline-block;
    width: 7px; height: 7px;
    border-radius: 50%;
    background: var(--accent);
    animation: pulse 1s infinite;
}
@keyframes pulse {
    0%,100% { opacity: 1; transform: scale(1); }
    50%      { opacity: 0.4; transform: scale(0.7); }
}

.stage-body {
    padding: 1.2rem 1.4rem;
    background: var(--surface);
    max-height: 340px;
    overflow-y: auto;
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.7;
    color: #b0b0c8;
    white-space: pre-wrap;
    word-break: break-word;
}
.stage-body::-webkit-scrollbar { width: 5px; }
.stage-body::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* ── Final report ── */
.report-card {
    max-width: 900px;
    margin: 0 auto 1.5rem;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2rem 2.4rem;
}
.report-title {
    font-family: 'Instrument Serif', serif;
    font-size: 1.5rem;
    color: var(--gold);
    margin-bottom: 1.2rem;
}
.report-body {
    font-size: 0.92rem;
    line-height: 1.8;
    color: var(--text);
    white-space: pre-wrap;
    word-break: break-word;
}
.feedback-card {
    max-width: 900px;
    margin: 0 auto 2rem;
    background: #0f1f1f;
    border: 1px solid #1a3a3a;
    border-radius: 16px;
    padding: 1.6rem 2.4rem;
}
.feedback-title {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #4db6ac;
    margin-bottom: 0.8rem;
}
.feedback-body {
    font-size: 0.88rem;
    line-height: 1.75;
    color: #a0c4c4;
    white-space: pre-wrap;
    word-break: break-word;
}

/* ── Divider ── */
.divider {
    max-width: 900px;
    margin: 1.5rem auto;
    border: none;
    border-top: 1px solid var(--border);
}

/* ── Reset button ── */
.reset-wrap { max-width: 900px; margin: 0 auto 3rem; text-align: right; }

/* info / error overrides */
[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-family: 'Geist', sans-serif !important;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def stage_card(key, icon, label, color_class, status, content=""):
    badge_map = {
        "waiting": '<span class="badge badge-waiting">○ Waiting</span>',
        "running": f'<span class="badge badge-running"><span class="pulse"></span> Running</span>',
        "done":    '<span class="badge badge-done">✓ Done</span>',
    }
    card_class = "active" if status == "running" else ("done" if status == "done" else "")
    body_html = f'<div class="stage-body">{content}</div>' if content else ""

    st.markdown(f"""
    <div class="stage-wrap">
      <div class="stage-card {card_class}">
        <div class="stage-header {color_class}">
          <span style="font-size:1.1rem">{icon}</span>
          <span style="color:#e8e8f0;font-weight:500">{label}</span>
          <span style="margin-left:auto">{badge_map[status]}</span>
        </div>
        {body_html}
      </div>
    </div>
    """, unsafe_allow_html=True)


# ── Session state defaults ─────────────────────────────────────────────────────
for k, v in {
    "running": False,
    "done": False,
    "state": {},
    "stage": 0,
    "topic": "",
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-eyebrow">Multi-Agent System</div>
  <h1 class="hero-title">Research <em>Pipeline</em></h1>
  <p class="hero-sub">Four autonomous agents working in sequence — search, read, write, critique.</p>
</div>
""", unsafe_allow_html=True)


# ── Input ──────────────────────────────────────────────────────────────────────
if not st.session_state.running and not st.session_state.done:
    st.markdown('<div class="input-card">', unsafe_allow_html=True)
    topic = st.text_input("Research Topic", placeholder="e.g. Quantum computing in drug discovery")
    run = st.button("Run Pipeline →")
    st.markdown('</div>', unsafe_allow_html=True)

    if run:
        if not topic.strip():
            st.warning("Please enter a topic.")
        else:
            st.session_state.topic = topic.strip()
            st.session_state.running = True
            st.session_state.stage = 1
            st.rerun()


# ── Pipeline execution ─────────────────────────────────────────────────────────
if st.session_state.running:
    state = st.session_state.state
    topic = st.session_state.topic

    st.markdown(f"""
    <div style="max-width:900px;margin:0 auto 1.5rem;font-family:'DM Mono',monospace;
                font-size:0.75rem;color:var(--muted,#6b6b80)">
      TOPIC — <span style="color:#e8e8f0">{topic}</span>
    </div>
    """, unsafe_allow_html=True)

    # Placeholders for all four stages
    ph = [st.empty() for _ in range(4)]

    stages_meta = [
        ("search", "🔍", "Search Agent",  "search"),
        ("reader", "📄", "Reader Agent",  "reader"),
        ("writer", "✍️",  "Writer Chain",  "writer"),
        ("critic", "🧐", "Critic Chain",  "critic"),
    ]

    def render_all(current, results):
        for i, (key, icon, label, cls) in enumerate(stages_meta):
            n = i + 1
            if n < current:
                status = "done"
                content = results.get(key, "")[:2000] + ("…" if len(results.get(key,"")) > 2000 else "")
            elif n == current:
                status = "running"
                content = ""
            else:
                status = "waiting"
                content = ""
            with ph[i]:
                stage_card(key, icon, label, cls, status, content)

    results = {}

    # Step 1 — Search
    render_all(1, results)
    search_agent = build_search_agent()
    sr = search_agent.invoke({"input": f"Search the web for recent and reliable information on: {topic}. Return titles, URLs, and short snippets."})
    results["search"] = sr["output"]
    state["search_results"] = results["search"]

    # Step 2 — Reader
    render_all(2, results)
    reader_agent = build_reader_agent()
    rr = reader_agent.invoke({"input": (
        "From the search results below:\n"
        "1) Extract all URLs\n"
        "2) Scrape each URL\n"
        "3) Return a concise bullet summary grouped by source, and include the source URL for each section\n\n"
        f"{state['search_results']}"
    )})
    results["reader"] = rr["output"]
    state["scraped_content"] = results["reader"]

    # Step 3 — Writer
    render_all(3, results)
    combined = (f"Search Results:\n{state['search_results']}\n\n"
                f"Detailed Scraped Content:\n{state['scraped_content']}\n\n")
    state["report"] = writer_chain.invoke({"topic": topic, "research": combined})
    results["writer"] = state["report"]

    # Step 4 — Critic
    render_all(4, results)
    state["feedback"] = critic_chain.invoke({"report": state["report"]})
    results["critic"] = state["feedback"]

    # All done — re-render all as done
    render_all(5, results)

    st.session_state.state = state
    st.session_state.running = False
    st.session_state.done = True
    time.sleep(0.3)
    st.rerun()


# ── Results ────────────────────────────────────────────────────────────────────
if st.session_state.done:
    state = st.session_state.state
    topic = st.session_state.topic

    st.markdown(f"""
    <div style="max-width:900px;margin:0 auto 1.5rem;font-family:'DM Mono',monospace;
                font-size:0.75rem;color:var(--muted,#6b6b80)">
      TOPIC — <span style="color:#e8e8f0">{topic}</span>
    </div>
    """, unsafe_allow_html=True)

    stages_meta = [
        ("search_results",  "🔍", "Search Agent",  "search"),
        ("scraped_content", "📄", "Reader Agent",  "reader"),
        ("report",          "✍️",  "Writer Chain",  "writer"),
        ("feedback",        "🧐", "Critic Chain",  "critic"),
    ]
    for key, icon, label, cls in stages_meta:
        content = state.get(key, "")
        snippet = content[:2000] + ("…" if len(content) > 2000 else "")
        stage_card(key, icon, label, cls, "done", snippet)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Full report
    st.markdown(f"""
    <div class="report-card">
      <div class="report-title">📋 Research Report</div>
      <div class="report-body">{state.get("report","")}</div>
    </div>
    """, unsafe_allow_html=True)

    # Critic feedback
    st.markdown(f"""
    <div class="feedback-card">
      <div class="feedback-title">Critic Feedback</div>
      <div class="feedback-body">{state.get("feedback","")}</div>
    </div>
    """, unsafe_allow_html=True)

    # Download buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        st.download_button(
            "⬇ Download Report",
            data=state.get("report", ""),
            file_name=f"report_{topic[:30].replace(' ','_')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            "⬇ Download Feedback",
            data=state.get("feedback", ""),
            file_name=f"feedback_{topic[:30].replace(' ','_')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with col3:
        if st.button("↩ New Research", use_container_width=True):
            for k in ["running", "done", "state", "stage", "topic"]:
                del st.session_state[k]
            st.rerun()