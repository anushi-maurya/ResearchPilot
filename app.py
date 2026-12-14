import re
import streamlit as st
from agents import build_search_agent, build_reader_agents, writer_chain, critic_chain

st.set_page_config(page_title="ResearchPilot · AI Research", page_icon="🧭", layout="wide")

# ----------------------------------------------------------------------------
# Styles
# ----------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=JetBrains+Mono:wght@400;600&display=swap');

:root {
  --bg: #0b0f17;
  --panel: rgba(255,255,255,0.04);
  --border: rgba(255,255,255,0.09);
  --text: #e6e9ef;
  --muted: #8b93a7;
  --teal: #2dd4bf;
  --violet: #a78bfa;
  --amber: #fbbf24;
  --red: #f87171;
}

.stApp {
  background:
    radial-gradient(900px 500px at 15% -10%, rgba(45,212,191,0.12), transparent 60%),
    radial-gradient(800px 500px at 100% 10%, rgba(167,139,250,0.12), transparent 60%),
    var(--bg);
  color: var(--text);
  font-family: 'Space Grotesk', sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { max-width: 1150px; padding-top: 3rem; }

/* Hero */
.eyebrow {
  font-family: 'JetBrains Mono', monospace; font-size: 0.75rem;
  letter-spacing: 0.35em; color: var(--teal); text-transform: uppercase;
}
.hero-title {
  font-size: clamp(2.6rem, 6vw, 4.4rem); font-weight: 700;
  line-height: 1.05; margin: 0.4rem 0 0.8rem; color: var(--text);
}
.hero-title span {
  background: linear-gradient(90deg, var(--teal), var(--violet));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero-sub { color: var(--muted); font-size: 1.05rem; max-width: 620px; }
.divider { height: 1px; background: var(--border); margin: 2.2rem 0 2rem; }

/* Labels */
.label {
  font-family: 'JetBrains Mono', monospace; font-size: 0.72rem;
  letter-spacing: 0.2em; color: var(--muted); text-transform: uppercase;
  margin-bottom: 0.4rem;
}

/* Input */
.stTextInput input {
  background: var(--panel) !important; color: var(--text) !important;
  border: 1px solid var(--border) !important; border-radius: 12px !important;
  padding: 0.85rem 1rem !important; font-size: 1rem !important;
}
.stTextInput input:focus { border-color: var(--teal) !important; box-shadow: 0 0 0 3px #000000 !important; }

/* Buttons */
.stButton > button {
  border-radius: 999px; border: 1px solid var(--border);
  background: var(--panel); color: var(--text);
  font-family: 'JetBrains Mono', monospace; font-size: 0.78rem;
  transition: all .15s ease;
}
.stButton > button:hover { border-color: var(--teal); color: var(--teal); }
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] {
  width: 100%; border-radius: 12px; border: none;
  background: linear-gradient(90deg, var(--teal), var(--violet));
  color: #0b0f17; font-family: 'Space Grotesk', sans-serif;
  font-weight: 700; font-size: 1rem; padding: 0.7rem 0;
  box-shadow: 0 8px 30px rgba(45,212,191,0.25);
}
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {
  color: #0b0f17; filter: brightness(1.08);
}

/* Pipeline cards */
.pipe-title { font-weight: 700; font-size: 1.2rem; margin-bottom: 0.8rem; }
.card {
  background: var(--panel); border: 1px solid var(--border);
  border-left: 3px solid var(--border);
  border-radius: 14px; padding: 0.9rem 1.1rem; margin-bottom: 0.7rem;
  transition: all .2s ease;
}
.card-top { display: flex; align-items: center; gap: 0.7rem; }
.num { font-family: 'JetBrains Mono', monospace; color: var(--muted); font-size: 0.8rem; }
.name { font-weight: 700; flex: 1; }
.badge {
  font-family: 'JetBrains Mono', monospace; font-size: 0.66rem;
  letter-spacing: 0.15em; padding: 0.2rem 0.55rem; border-radius: 999px;
  border: 1px solid var(--border); color: var(--muted);
}
.desc { color: var(--muted); font-size: 0.85rem; margin-top: 0.3rem; padding-left: 1.75rem; }

.card.running { border-left-color: var(--amber); animation: pulse 1.4s ease-in-out infinite; }
.card.running .badge { color: var(--amber); border-color: var(--amber); }
.card.done { border-left-color: var(--teal); }
.card.done .badge { color: var(--teal); border-color: var(--teal); }
.card.error { border-left-color: var(--red); }
.card.error .badge { color: var(--red); border-color: var(--red); }
@keyframes pulse { 0%,100% { box-shadow: 0 0 0 rgba(251,191,36,0); } 50% { box-shadow: 0 0 22px rgba(251,191,36,0.18); } }

/* Results */
.stTabs [data-baseweb="tab"] { color: var(--muted); font-family: 'JetBrains Mono', monospace; }
.stTabs [aria-selected="true"] { color: var(--teal) !important; }
.score-box {
  background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
  padding: 1rem 1.2rem; text-align: center;
}
.score-num { font-size: 2.4rem; font-weight: 700; color: var(--teal); }
.footer {
  text-align: center; color: var(--muted); font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem; margin-top: 3rem; letter-spacing: 0.08em;
}

/* FINAL OVERRIDE: readable text in the topic box */
[data-testid="stTextInput"] input,
[data-testid="stTextInput"] input:focus,
[data-testid="stTextInput"] input:active {
  color: #0b0f17 !important;
  -webkit-text-fill-color: #0b0f17 !important;
  caret-color: #0b0f17 !important;
  background-color: #ffffff !important;
  font-weight: 500 !important;
}
[data-testid="stTextInput"] input::placeholder {
  color: #6b7280 !important;
  -webkit-text-fill-color: #6b7280 !important;
}

</style>

""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# State
# ----------------------------------------------------------------------------
STEPS = [
    ("Search Agent", "Finds recent, reliable sources on the web"),
    ("Reader Agent", "Scrapes the best source for deeper content"),
    ("Writer Chain", "Drafts a structured research report"),
    ("Critic Chain", "Scores the report and suggests improvements"),
]
LABELS = {"waiting": "IDLE", "running": "RUNNING", "done": "DONE", "error": "FAILED"}
EXAMPLES = ["Agentic AI in 2026", "Solid-state batteries", "mRNA vaccine research"]

ss = st.session_state
ss.setdefault("topic", "")
ss.setdefault("statuses", ["waiting"] * 4)
ss.setdefault("result", None)
ss.setdefault("result_topic", "")


def set_topic(t):
    ss.topic = t


def as_text(value) -> str:
    return value.content if hasattr(value, "content") else str(value)


def pipeline_html(statuses) -> str:
    html = '<div class="pipe-title">Agent Pipeline</div>'
    for i, ((name, desc), s) in enumerate(zip(STEPS, statuses)):
        html += (
            f'<div class="card {s}"><div class="card-top">'
            f'<span class="num">0{i+1}</span><span class="name">{name}</span>'
            f'<span class="badge">{LABELS[s]}</span></div>'
            f'<div class="desc">{desc}</div></div>'
        )
    return html


# ----------------------------------------------------------------------------
# Hero
# ----------------------------------------------------------------------------
st.markdown("""
<div class="eyebrow">Autonomous research · 4 agents</div>
<div class="hero-title">Research<span>Pilot</span></div>
<div class="hero-sub">Give it a topic. A search agent, a reader agent, a writer and a critic
work in sequence to turn the open web into a reviewed research report.</div>
<div class="divider"></div>
""", unsafe_allow_html=True)

left, right = st.columns([1.15, 1], gap="large")

with right:
    pipe_slot = st.empty()
    pipe_slot.markdown(pipeline_html(ss.statuses), unsafe_allow_html=True)

with left:
    st.markdown('<div class="label">Research topic</div>', unsafe_allow_html=True)
    st.text_input("Research topic", key="topic", label_visibility="collapsed",
                  placeholder="e.g. Small language models on edge devices")
    run = st.button("Run research  →", type="primary")

    st.markdown('<div class="label" style="margin-top:1.4rem">Quick start</div>', unsafe_allow_html=True)
    chip_cols = st.columns(len(EXAMPLES))
    for col, ex in zip(chip_cols, EXAMPLES):
        col.button(ex, on_click=set_topic, args=(ex,), use_container_width=True)


# ----------------------------------------------------------------------------
# Run (mirrors pipeline.py, but updates the cards after every step)
# ----------------------------------------------------------------------------
def update(i, status):
    ss.statuses[i] = status
    pipe_slot.markdown(pipeline_html(ss.statuses), unsafe_allow_html=True)


if run:
    topic = ss.topic.strip()
    if not topic:
        left.warning("Enter a topic first.")
    else:
        ss.statuses = ["waiting"] * 4
        ss.result = None
        state, step = {}, 0
        try:
            update(0, "running")
            r = build_search_agent().invoke({"messages": [
                ("user", f"Find recent, reliable and detailed information about: {topic}")]})
            state["search_results"] = as_text(r["messages"][-1])
            update(0, "done")

            step = 1
            update(1, "running")
            r = build_reader_agents().invoke({"messages": [("user",
                f"Based on the following search results about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{state['search_results'][:800]}")]})
            state["scraped_content"] = as_text(r["messages"][-1])
            update(1, "done")

            step = 2
            update(2, "running")
            state["report"] = writer_chain.invoke({
                "topic": topic,
                "research": f"SEARCH RESULTS : \n {state['search_results']} \n\n"
                            f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}",
            })
            update(2, "done")

            step = 3
            update(3, "running")
            state["feedback"] = critic_chain.invoke({"report": state["report"]})
            update(3, "done")

            ss.result, ss.result_topic = state, topic
        except Exception as e:
            update(step, "error")
            st.error(f"{STEPS[step][0]} failed: {e}")

# ----------------------------------------------------------------------------
# Results
# ----------------------------------------------------------------------------
res = ss.result
if res:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    head, score_col = st.columns([3, 1])
    head.markdown(f'<div class="label">Report</div><div class="pipe-title" style="font-size:1.6rem">'
                  f'{ss.result_topic}</div>', unsafe_allow_html=True)

    m = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", as_text(res["feedback"]))
    if m:
        score_col.markdown(f'<div class="score-box"><div class="label">Critic score</div>'
                           f'<div class="score-num">{m.group(1)}/10</div></div>',
                           unsafe_allow_html=True)

    t1, t2, t3, t4 = st.tabs(["Report", "Critic", "Search results", "Scraped content"])
    with t1:
        st.markdown(as_text(res["report"]))
        st.download_button("Download .md", as_text(res["report"]),
                           file_name=f"{ss.result_topic[:40].replace(' ', '_')}.md",
                           mime="text/markdown")
    with t2:
        st.markdown(as_text(res["feedback"]))
    with t3:
        st.markdown(as_text(res["search_results"]))
    with t4:
        st.markdown(as_text(res["scraped_content"]))

st.markdown('<div class="footer">ResearchPilot · LangChain + Groq multi-agent pipeline · Streamlit</div>',
            unsafe_allow_html=True)
