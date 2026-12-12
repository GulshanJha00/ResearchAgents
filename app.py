import html as _html
import re
import time
from datetime import datetime
from urllib.parse import urlparse

import streamlit as st

from agent import (
    built_search_agent,
    built_reader_agent,
    writer_chain,
    critic_chain,
)

st.set_page_config(
    page_title="Multi-Agent Research",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&display=swap');

:root{
  --bg:#0F1226; --surface:#171B38; --surface2:#1E2347; --line:#2A3060;
  --tx:#E8EAF6; --mute:#9AA0C8; --accent:#6C8CFF; --accent-soft:rgba(108,140,255,.14);
  --ok:#3DDBA9; --warn:#FFC46B; --bad:#FF7A7A;
  --violet:#B388FF; --pink:#FF7EB6; --cyan:#4DD8F0;
}
html, body, .stApp{
  background:radial-gradient(900px 500px at 8% -8%, rgba(179,136,255,.20), transparent 60%),
             radial-gradient(800px 500px at 100% 0%, rgba(77,216,240,.15), transparent 60%),
             radial-gradient(700px 420px at 50% 100%, rgba(255,126,182,.10), transparent 60%), var(--bg);
  background-attachment:fixed; color:var(--tx); font-family:'Manrope',sans-serif; }
html, [data-testid="stMain"]{ scroll-behavior:smooth; }
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="collapsedControl"]{ display:none !important; }
.block-container{ max-width:1080px; padding-top:6.5rem; padding-bottom:2rem; }
.stMarkdown p, .stMarkdown li{ color:var(--tx); }
a{ color:var(--accent); }

/* hero */
.hero h1{ font-size:2.6rem; font-weight:800; letter-spacing:-.03em; margin:0 0 .5rem; color:var(--tx); line-height:1.1; padding:0; }
.badge{ display:inline-flex; align-items:center; gap:.5rem; padding:.35rem .8rem; margin-bottom:1rem; border-radius:999px; font-size:.82rem; font-weight:600;
  color:var(--cyan); background:rgba(77,216,240,.1); border:1px solid rgba(77,216,240,.35); }
.badge i{ width:7px; height:7px; border-radius:50%; background:var(--cyan); animation:blink 1.8s ease-in-out infinite; }
@keyframes blink{ 50%{ opacity:.25; } }
.hero p{ color:var(--mute); font-size:1.05rem; max-width:620px; margin:0 0 1.6rem; line-height:1.6; }

/* input */
.stTextInput input{
  background:var(--surface); border:1px solid var(--line); border-radius:12px; color:var(--tx);
  padding:.95rem 1.1rem; font-size:1rem; font-family:'Manrope',sans-serif; transition:border-color .2s, box-shadow .2s;
}
.stTextInput input:focus{ border-color:var(--accent); box-shadow:0 0 0 3px var(--accent-soft); }
.stTextInput input::placeholder{ color:#6B729C; }
.stButton>button{
  background:var(--surface); color:var(--tx); border:1px solid var(--line); border-radius:12px;
  font-family:'Manrope',sans-serif; font-weight:600; padding:.55rem 1rem; transition:all .18s ease;
}
.stButton>button:hover{ border-color:var(--accent); color:#fff; background:var(--surface2); transform:translateY(-1px); }
.stButton>button:focus-visible{ outline:2px solid var(--accent); outline-offset:2px; }
.stButton>button[kind="primary"]{ background:linear-gradient(135deg,var(--accent),var(--violet)); border-color:transparent; color:#fff; font-weight:700; padding:.95rem 1rem; box-shadow:0 8px 24px rgba(108,140,255,.35); }
.stButton>button[kind="primary"]:hover{ background:linear-gradient(135deg,#8AA3FF,#C9A8FF); color:#fff; box-shadow:0 10px 30px rgba(179,136,255,.45); }
.chips-label{ color:var(--mute); font-size:.85rem; margin:.9rem 0 .4rem; }
.stColumn .stButton>button:not([kind="primary"]){ font-size:.85rem; font-weight:500; color:var(--mute); padding:.4rem .8rem; border-radius:999px; }

/* tracker */
.trk{ position:relative; display:grid; grid-template-columns:repeat(4,1fr); margin:2.2rem 0 1rem; padding:1.6rem 1rem 1.3rem;
  background:var(--surface); border:1px solid var(--line); border-radius:18px; }
.trk-line{ position:absolute; top:2.9rem; left:12.5%; right:12.5%; height:3px; background:var(--line); border-radius:3px; }
.trk-fill{ height:100%; background:linear-gradient(90deg,var(--accent),var(--violet),var(--pink),var(--ok)); border-radius:3px; transition:width .9s cubic-bezier(.4,0,.2,1); }
.trk-node{ position:relative; text-align:center; z-index:1; }
.trk-dot{ width:2.6rem; height:2.6rem; margin:0 auto .7rem; border-radius:50%; display:flex; align-items:center; justify-content:center;
  background:var(--bg); border:2px solid var(--line); color:var(--mute); transition:all .4s ease; }
.trk-dot svg{ width:1.15rem; height:1.15rem; }
.trk-node.active .trk-dot{ border-color:var(--c); color:var(--c); background:color-mix(in srgb,var(--c) 16%,transparent); animation:pulse 1.6s ease-out infinite; }
.trk-node.done .trk-dot{ border-color:var(--c); background:var(--c); color:#0B1030; }
.trk-node.error .trk-dot{ border-color:var(--bad); background:var(--bad); color:#2B0707; }
.trk-name{ font-weight:700; font-size:.95rem; }
.trk-sub{ color:var(--mute); font-size:.8rem; margin-top:.15rem; min-height:1.1rem; }
.trk-node.active .trk-sub, .trk-node.done .trk-sub{ color:var(--c); }
@keyframes pulse{ 0%{ box-shadow:0 0 0 0 color-mix(in srgb,var(--c) 55%,transparent);} 100%{ box-shadow:0 0 0 14px transparent;} }

/* stats */
.stats{ display:grid; grid-template-columns:1.1fr 1fr 1fr 1fr; gap:1rem; margin:1.4rem 0 1.2rem; }
.stat{ background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:1.1rem 1.2rem; display:flex; flex-direction:column; justify-content:center; }
.stat .v{ font-size:1.7rem; font-weight:800; letter-spacing:-.02em; }
.stat .l{ color:var(--mute); font-size:.82rem; margin-top:.1rem; }
.stat.score{ flex-direction:row; align-items:center; gap:1rem; }
.ring{ width:68px; height:68px; transform:rotate(-90deg); flex:none; }
.ring circle{ fill:none; stroke-width:7; }
.ring .bg{ stroke:var(--line); }
.ring .fg{ stroke-linecap:round; stroke-dasharray:263.9; stroke-dashoffset:var(--off); animation:draw 1.2s cubic-bezier(.4,0,.2,1) both; }
@keyframes draw{ from{ stroke-dashoffset:263.9; } }

.stat.c-violet{ border-top:3px solid var(--violet); } .stat.c-violet .v{ color:var(--violet); }
.stat.c-cyan{ border-top:3px solid var(--cyan); } .stat.c-cyan .v{ color:var(--cyan); }
.stat.c-pink{ border-top:3px solid var(--pink); } .stat.c-pink .v{ color:var(--pink); }

/* tabs */
[data-baseweb="tab-list"]{ gap:.4rem; background:var(--surface); padding:.35rem; border-radius:14px; border:1px solid var(--line); width:fit-content; }
[data-baseweb="tab"]{ background:transparent; border-radius:10px; padding:.55rem 1.1rem; height:auto; color:var(--mute); font-weight:600; transition:all .2s; }
[data-baseweb="tab"]:hover{ color:var(--tx); }
[data-baseweb="tab"][aria-selected="true"]{ background:linear-gradient(135deg,var(--accent),var(--violet)); color:#fff; box-shadow:0 6px 18px rgba(108,140,255,.35); }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"]{ display:none; }
[data-baseweb="tab-panel"]{ padding-top:1.4rem; animation:tabin .35s ease both; }
@keyframes tabin{ from{ opacity:0; transform:translateY(8px);} to{ opacity:1; transform:none;} }

/* report */
.rep-head{ display:flex; justify-content:space-between; align-items:baseline; gap:1rem; margin-bottom:.4rem; }
.rep-head .t{ font-weight:700; font-size:1.05rem; }
.rep-head .m{ color:var(--mute); font-size:.85rem; }
[data-baseweb="tab-panel"] .stMarkdown{ font-family:'Newsreader',Georgia,serif; font-size:1.12rem; line-height:1.75; max-width:760px; }
[data-baseweb="tab-panel"] .stMarkdown h1, [data-baseweb="tab-panel"] .stMarkdown h2, [data-baseweb="tab-panel"] .stMarkdown h3{
  font-family:'Manrope',sans-serif; letter-spacing:-.02em; margin-top:1.8rem; }
[data-baseweb="tab-panel"] .stMarkdown h2{ font-size:1.4rem; border-bottom:2px solid var(--violet); padding-bottom:.4rem; color:var(--tx); }
[data-baseweb="tab-panel"] .stMarkdown strong{ color:var(--cyan); }
.stDownloadButton>button{ background:var(--surface); color:var(--tx); border:1px solid var(--line); border-radius:12px; font-weight:600; transition:all .18s; }
.stDownloadButton>button:hover{ border-color:var(--accent); color:#fff; transform:translateY(-1px); }

/* feedback */
.fb-grid{ display:grid; grid-template-columns:1fr 1fr; gap:1rem; }
.fb-col{ background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:1.2rem 1.3rem; }
.fb-col h4{ margin:0 0 .8rem; font-size:1rem; font-weight:700; color:var(--tx); padding:0; }
.fb-col.good{ border-top:3px solid var(--ok); } .fb-col.bad{ border-top:3px solid var(--warn); }
.fb-item{ padding:.55rem 0; border-top:1px solid var(--line); font-size:.95rem; line-height:1.55; color:var(--tx); font-family:'Manrope',sans-serif; }
.fb-item:first-of-type{ border-top:none; padding-top:0; }
.verdict{ margin-top:1rem; background:linear-gradient(135deg,rgba(108,140,255,.18),rgba(255,126,182,.14)); border:1px solid var(--violet); border-radius:14px; padding:1.1rem 1.3rem; font-size:1.05rem; font-weight:600; font-family:'Manrope',sans-serif; }

/* sources */
.src{ display:flex; align-items:center; gap:.9rem; padding:.9rem 1.1rem; margin-bottom:.7rem; background:var(--surface); border:1px solid var(--line);
  border-radius:14px; text-decoration:none; transition:all .2s; font-family:'Manrope',sans-serif; }
.src:nth-child(4n+1){ border-left:4px solid var(--accent); } .src:nth-child(4n+2){ border-left:4px solid var(--violet); }
.src:nth-child(4n+3){ border-left:4px solid var(--pink); } .src:nth-child(4n+4){ border-left:4px solid var(--cyan); }
.src:hover{ border-color:var(--accent); background:var(--surface2); transform:translateX(4px); }
.src img{ width:28px; height:28px; border-radius:6px; background:#fff; padding:2px; }
.src .d{ font-weight:700; color:var(--tx); font-size:.95rem; }
.src .u{ color:var(--mute); font-size:.8rem; word-break:break-all; }

/* raw */
.raw-title{ font-weight:700; margin:0 0 .5rem; font-family:'Manrope',sans-serif; }
.raw{ background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:1.1rem 1.3rem; max-height:340px; overflow:auto;
  color:var(--mute); font-size:.9rem; line-height:1.6; white-space:pre-wrap; margin-bottom:1.4rem; font-family:'Manrope',sans-serif; }

.err{ background:rgba(255,122,122,.1); border:1px solid var(--bad); border-radius:14px; padding:1rem 1.2rem; margin-top:1rem; }

/* navbar */
.nav{ position:fixed; top:0; left:0; right:0; z-index:999; background:rgba(15,18,38,.72); backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px); border-bottom:1px solid var(--line); }
.nav-in{ max-width:1080px; margin:0 auto; padding:.75rem 1.2rem; display:flex; align-items:center; justify-content:space-between; gap:1rem; position:relative; }
.brand{ display:flex; align-items:center; gap:.65rem; font-weight:800; font-size:1.05rem; letter-spacing:-.01em; color:var(--tx) !important; text-decoration:none; }
.logo{ width:2rem; height:2rem; border-radius:10px; display:flex; align-items:center; justify-content:center; color:#fff;
  background:linear-gradient(135deg,var(--accent),var(--violet),var(--pink)); box-shadow:0 4px 14px rgba(179,136,255,.4); }
.logo svg{ width:1.05rem; height:1.05rem; }
.links{ display:flex; align-items:center; gap:.3rem; }
.links a, .menu-pop a{ color:var(--mute) !important; text-decoration:none; font-weight:600; font-size:.92rem; padding:.45rem .9rem; border-radius:10px; transition:all .18s; }
.links a:hover, .menu-pop a:hover{ color:#fff !important; background:var(--accent-soft); }
.links a.cta{ color:#fff !important; background:linear-gradient(135deg,var(--accent),var(--violet)); margin-left:.4rem; }
.links a.cta:hover{ filter:brightness(1.12); }
.menu{ display:none; }
.menu summary{ list-style:none; cursor:pointer; color:var(--tx); font-weight:600; font-size:.9rem; padding:.45rem .9rem; border:1px solid var(--line); border-radius:10px; background:var(--surface); }
.menu summary::-webkit-details-marker{ display:none; }
.menu-pop{ position:absolute; right:1.2rem; top:3.6rem; min-width:210px; display:flex; flex-direction:column; gap:.2rem; padding:.6rem; background:var(--surface); border:1px solid var(--line); border-radius:14px; box-shadow:0 16px 40px rgba(0,0,0,.4); animation:tabin .25s ease both; }

/* sections */
.sec{ scroll-margin-top:90px; margin-top:3.5rem; }
.sec h2{ font-size:1.6rem; font-weight:800; letter-spacing:-.02em; margin:0 0 .4rem; padding:0; color:var(--tx); }
.sec .lead{ color:var(--mute); max-width:620px; line-height:1.6; margin:0 0 1.4rem; }
.how{ display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; }
.how-card{ background:var(--surface); border:1px solid var(--line); border-top:3px solid var(--c); border-radius:16px; padding:1.3rem; transition:transform .2s, box-shadow .2s, border-color .2s; }
.how-card:hover{ transform:translateY(-4px); box-shadow:0 14px 34px color-mix(in srgb,var(--c) 22%,transparent); border-color:var(--c); }
.how-ic{ width:2.6rem; height:2.6rem; border-radius:12px; display:flex; align-items:center; justify-content:center; margin-bottom:.9rem; color:var(--c); background:color-mix(in srgb,var(--c) 15%,transparent); }
.how-ic svg{ width:1.25rem; height:1.25rem; }
.how-card h3{ font-size:1.05rem; margin:0 0 .35rem; padding:0; color:var(--tx); }
.how-card p{ margin:0; color:var(--mute); font-size:.9rem; line-height:1.55; }
.pills{ display:flex; flex-wrap:wrap; gap:.6rem; }
.pill{ padding:.45rem .95rem; border-radius:999px; font-size:.85rem; font-weight:600; color:var(--c); background:color-mix(in srgb,var(--c) 12%,transparent); border:1px solid color-mix(in srgb,var(--c) 40%,transparent); }

/* footer */
.foot{ margin-top:4rem; padding-top:2.2rem; border-top:1px solid var(--line); }
.foot-grid{ display:grid; grid-template-columns:2fr 1fr 1fr; gap:2rem; }
.foot-brand p{ color:var(--mute); font-size:.9rem; line-height:1.6; max-width:340px; margin:.8rem 0 0; }
.foot h5{ margin:0 0 .8rem; font-size:.95rem; font-weight:700; color:var(--tx); padding:0; }
.foot-col a, .foot-col span{ display:block; color:var(--mute) !important; font-size:.9rem; text-decoration:none; padding:.22rem 0; transition:color .15s; }
.foot-col a:hover{ color:var(--accent) !important; }
.foot-bar{ display:flex; justify-content:space-between; flex-wrap:wrap; gap:.6rem; margin-top:2rem; padding:1.1rem 0 .5rem; border-top:1px solid var(--line); color:var(--mute); font-size:.84rem; }

/* responsive */
@media (max-width:1000px){
  .how, .stats{ grid-template-columns:repeat(2,1fr); }
  .foot-grid{ grid-template-columns:1fr 1fr; } .foot-brand{ grid-column:1 / -1; }
}
@media (max-width:820px){
  .links{ display:none; } .menu{ display:block; }
}
@media (max-width:760px){
  .block-container{ padding-left:1rem; padding-right:1rem; padding-top:5.5rem; }
  .trk{ grid-template-columns:repeat(2,1fr); row-gap:1.4rem; } .trk-line{ display:none; }
  .stats, .fb-grid, .how, .foot-grid{ grid-template-columns:1fr; }
  .hero h1{ font-size:1.9rem; } .sec h2{ font-size:1.35rem; }
  [data-baseweb="tab-list"]{ width:100%; overflow-x:auto; }
  [data-baseweb="tab"]{ padding:.5rem .8rem; white-space:nowrap; }
  .rep-head{ flex-direction:column; gap:.2rem; }
}
@media (prefers-reduced-motion:reduce){ *{ animation:none !important; transition:none !important; } }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def h(s: str) -> str:
    """Collapse HTML so Streamlit's markdown doesn't treat indents as code blocks."""
    return "".join(line.strip() for line in s.splitlines())


def esc(s) -> str:
    return _html.escape(str(s))


ICONS = {
    "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
    "read": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/></svg>',
    "write": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/></svg>',
    "review": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="m9 12 2 2 4-4"/></svg>',
    "done": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5L20 7"/></svg>',
    "error": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>',
}
STEP_COLORS = ["var(--accent)", "var(--violet)", "var(--pink)", "var(--ok)"]
STEPS = [
    ("search", "Search", "Finding sources"),
    ("read", "Read", "Reading top source"),
    ("write", "Write", "Drafting report"),
    ("review", "Review", "Critic scoring"),
]


def tracker_html(states, times) -> str:
    done = sum(1 for s in states if s == "done")
    nodes = ""
    for i, (icon, name, active_text) in enumerate(STEPS):
        s = states[i]
        sub = {
            "pending": "Waiting",
            "active": active_text + "…",
            "done": f"Done in {times[i]:.1f}s" if times[i] is not None else "Done",
            "error": "Failed",
        }[s]
        ic = ICONS["done"] if s == "done" else ICONS["error"] if s == "error" else ICONS[icon]
        nodes += f'<div class="trk-node {s}" style="--c:{STEP_COLORS[i]}"><div class="trk-dot">{ic}</div><div class="trk-name">{name}</div><div class="trk-sub">{sub}</div></div>'
    pct = min(done / 3 * 100, 100)
    return h(f'<div class="trk"><div class="trk-line"><div class="trk-fill" style="width:{pct}%"></div></div>{nodes}</div>')


def extract_score(feedback: str):
    m = re.search(r"Score:\s*\**\s*(\d+(?:\.\d+)?)\s*/\s*10", feedback)
    return float(m.group(1)) if m else None


def clean_bullets(block: str):
    items = []
    for line in block.splitlines():
        line = re.sub(r"^\s*[-*•]\s*", "", line).replace("**", "").strip()
        if line:
            items.append(line)
    return items


def parse_feedback(text: str):
    s = re.search(r"Strengths:\s*(.*?)(?=Areas to Improve:|$)", text, re.S | re.I)
    a = re.search(r"Areas to Improve:\s*(.*?)(?=One line verdict:|$)", text, re.S | re.I)
    v = re.search(r"One line verdict:\s*(.*)", text, re.S | re.I)
    return (
        clean_bullets(s.group(1)) if s else [],
        clean_bullets(a.group(1)) if a else [],
        v.group(1).replace("**", "").strip() if v else "",
    )


def extract_urls(*texts):
    seen, out = set(), []
    for t in texts:
        for u in re.findall(r"https?://[^\s)\]>\"'|]+", t or ""):
            u = u.rstrip(".,;")
            if u not in seen:
                seen.add(u)
                out.append(u)
    return out


# ---------------------------------------------------------------------------
# Pipeline (same steps as pipeline.py, with live progress)
# ---------------------------------------------------------------------------
def run_pipeline(topic: str, slot) -> dict:
    states = ["pending"] * 4
    times = [None] * 4
    out = {"topic": topic}
    current = 0

    def start(i):
        nonlocal current
        current = i
        states[i] = "active"
        slot.markdown(tracker_html(states, times), unsafe_allow_html=True)
        return time.time()

    def finish(i, t0):
        times[i] = time.time() - t0
        states[i] = "done"
        slot.markdown(tracker_html(states, times), unsafe_allow_html=True)

    try:
        t0 = start(0)
        r = built_search_agent().invoke(
            {"messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]}
        )
        out["search_result"] = r["messages"][-1].content
        finish(0, t0)

        t0 = start(1)
        r = built_reader_agent().invoke(
            {
                "messages": [
                    (
                        "user",
                        f"Based on the following search results about '{topic}', "
                        f"pick the most relevant URL and scrape it for deeper content.\n\n"
                        f"Search Results:\n {out['search_result'][:800]}",
                    )
                ]
            }
        )
        out["scraped_content"] = r["messages"][-1].content
        finish(1, t0)

        t0 = start(2)
        combined = (
            f"SEARCH RESULTS : \n {out['search_result']} \n\n"
            f"DETAILED SCRAPED CONTENT : \n {out['scraped_content']}"
        )
        out["report"] = writer_chain.invoke({"topic": topic, "research": combined})
        finish(2, t0)

        t0 = start(3)
        out["feedback"] = critic_chain.invoke({"report": out["report"]})
        finish(3, t0)
    except Exception as e:
        states[current] = "error"
        slot.markdown(tracker_html(states, times), unsafe_allow_html=True)
        st.markdown(
            f'<div class="err"><b>The {STEPS[current][1].lower()} step failed.</b><br>{esc(e)}<br>'
            f'<span style="color:var(--mute)">Check your API keys in .env and try again.</span></div>',
            unsafe_allow_html=True,
        )
        return {}

    out["states"], out["times"] = states, times
    out["created_at"] = datetime.now().strftime("%d %b %Y, %H:%M")
    return out


# ---------------------------------------------------------------------------
# Hero + input
# ---------------------------------------------------------------------------
NAV = h(f"""<div class="nav"><div class="nav-in">
<a class="brand" href="#top" target="_self"><span class="logo">{ICONS["search"]}</span>ResearchAgents</a>
<nav class="links"><a href="#top" target="_self">Research</a><a href="#how" target="_self">How it works</a><a href="#about" target="_self">About</a><a class="cta" href="#top" target="_self">New research</a></nav>
<details class="menu"><summary>Menu</summary><div class="menu-pop"><a href="#top" target="_self">Research</a><a href="#how" target="_self">How it works</a><a href="#about" target="_self">About</a></div></details>
</div></div><div id="top"></div>""")
st.markdown(NAV, unsafe_allow_html=True)

st.markdown(
    h("""<div class="hero"><div class="badge"><i></i>Powered by LangChain, Groq and Tavily</div><h1>Research any topic, reviewed before you read it</h1>
    <p>Four agents search the web, read the strongest source, write a structured report and score it.</p></div>"""),
    unsafe_allow_html=True,
)

EXAMPLES = [
    "Solid-state batteries",
    "Quantum computing in 2026",
    "India's space program",
    "Small language models",
]


def queue_run():
    st.session_state["run_now"] = True


def pick(example: str):
    st.session_state["topic_input"] = example
    st.session_state["run_now"] = True


c1, c2 = st.columns([5, 1.2])
with c1:
    st.text_input(
        "Topic",
        key="topic_input",
        placeholder="What do you want to research?",
        on_change=queue_run,
        label_visibility="collapsed",
    )
with c2:
    st.button("Start research", type="primary", use_container_width=True, on_click=queue_run)

st.markdown('<div class="chips-label">Try an example</div>', unsafe_allow_html=True)
chip_cols = st.columns(len(EXAMPLES))
for col, ex in zip(chip_cols, EXAMPLES):
    col.button(ex, key=f"chip_{ex}", on_click=pick, args=(ex,), use_container_width=True)

tracker_slot = st.empty()

if st.session_state.pop("run_now", False):
    topic = st.session_state.get("topic_input", "").strip()
    if not topic:
        st.warning("Enter a topic to start.")
    else:
        st.session_state.pop("result", None)
        res = run_pipeline(topic, tracker_slot)
        if res:
            st.session_state["result"] = res

# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
res = st.session_state.get("result")
if res:
    tracker_slot.markdown(tracker_html(res["states"], res["times"]), unsafe_allow_html=True)

    score = extract_score(res["feedback"])
    words = len(res["report"].split())
    urls = extract_urls(res["search_result"], res["scraped_content"])
    total = sum(t for t in res["times"] if t)

    if score is not None:
        color = "var(--ok)" if score >= 8 else "var(--warn)" if score >= 6 else "var(--bad)"
        off = 263.9 * (1 - score / 10)
        score_card = (
            f'<div class="stat score" style="border-top:3px solid {color}"><svg class="ring" viewBox="0 0 100 100">'
            f'<circle class="bg" cx="50" cy="50" r="42"/>'
            f'<circle class="fg" cx="50" cy="50" r="42" style="stroke:{color};--off:{off}"/></svg>'
            f'<div><div class="v">{score:g}/10</div><div class="l">Critic score</div></div></div>'
        )
    else:
        score_card = '<div class="stat"><div class="v">–</div><div class="l">Critic score</div></div>'

    st.markdown(
        h(f"""<div class="stats">{score_card}
        <div class="stat c-violet"><div class="v">{words:,}</div><div class="l">Words in report</div></div>
        <div class="stat c-cyan"><div class="v">{len(urls)}</div><div class="l">Sources found</div></div>
        <div class="stat c-pink"><div class="v">{total:.0f}s</div><div class="l">Total time</div></div></div>"""),
        unsafe_allow_html=True,
    )

    tab_report, tab_review, tab_src, tab_raw = st.tabs(
        ["Report", "Critic review", "Sources", "Raw research"]
    )

    with tab_report:
        st.markdown(
            h(f'<div class="rep-head"><span class="t">{esc(res["topic"])}</span><span class="m">{res["created_at"]}</span></div>'),
            unsafe_allow_html=True,
        )
        st.markdown(res["report"])
        st.download_button(
            "Download report (.md)",
            data=res["report"],
            file_name="research_report.md",
            mime="text/markdown",
        )

    with tab_review:
        good, bad, verdict = parse_feedback(res["feedback"])
        if good or bad or verdict:
            g = "".join(f'<div class="fb-item">{esc(x)}</div>' for x in good) or '<div class="fb-item">No strengths listed.</div>'
            b = "".join(f'<div class="fb-item">{esc(x)}</div>' for x in bad) or '<div class="fb-item">No improvements listed.</div>'
            st.markdown(
                h(f"""<div class="fb-grid">
                <div class="fb-col good"><h4>Strengths</h4>{g}</div>
                <div class="fb-col bad"><h4>Areas to improve</h4>{b}</div></div>
                <div class="verdict">{esc(verdict)}</div>"""),
                unsafe_allow_html=True,
            )
        else:
            st.markdown(res["feedback"])

    with tab_src:
        if urls:
            cards = ""
            for u in urls:
                dom = urlparse(u).netloc.replace("www.", "")
                cards += (
                    f'<a class="src" href="{esc(u)}" target="_blank" rel="noopener">'
                    f'<img src="https://www.google.com/s2/favicons?domain={esc(dom)}&sz=64" alt="">'
                    f'<div><div class="d">{esc(dom)}</div><div class="u">{esc(u)}</div></div></a>'
                )
            st.markdown(h(cards), unsafe_allow_html=True)
        else:
            st.info("No source URLs were found in the research output.")

    with tab_raw:
        st.markdown(
            f'<div class="raw-title">Search results</div><div class="raw">{esc(res["search_result"])}</div>'
            f'<div class="raw-title">Scraped content</div><div class="raw">{esc(res["scraped_content"])}</div>',
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# How it works, about, footer
# ---------------------------------------------------------------------------
HOW = [
    ("search", "Search agent", "Queries the web through Tavily and returns titles, links and snippets."),
    ("read", "Reader agent", "Opens the strongest source and pulls out its clean text."),
    ("write", "Writer", "Combines everything into an introduction, key findings and conclusion."),
    ("review", "Critic", "Scores the report out of 10 and lists what to strengthen."),
]
how_cards = "".join(
    f'<div class="how-card" style="--c:{STEP_COLORS[i]}"><div class="how-ic">{ICONS[ic]}</div><h3>{t}</h3><p>{d}</p></div>'
    for i, (ic, t, d) in enumerate(HOW)
)
TECH = [("LangChain", "var(--accent)"), ("Groq", "var(--pink)"), ("Tavily", "var(--cyan)"),
        ("BeautifulSoup", "var(--warn)"), ("Streamlit", "var(--bad)"), ("Python", "var(--ok)")]
pills = "".join(f'<span class="pill" style="--c:{c}">{n}</span>' for n, c in TECH)

st.markdown(
    h(f"""<div class="sec" id="how"><h2>How it works</h2>
    <p class="lead">Each topic passes through four stages. You can watch them finish in the tracker above.</p>
    <div class="how">{how_cards}</div></div>
    <div class="sec" id="about"><h2>About</h2>
    <p class="lead">A multi-agent pipeline that turns a topic into a sourced, reviewed report. Agents handle search and reading, chains handle writing and critique.</p>
    <div class="pills">{pills}</div></div>
    <div class="foot"><div class="foot-grid">
      <div class="foot-brand"><a class="brand" href="#top" target="_self"><span class="logo">{ICONS["search"]}</span>ResearchAgents</a>
      <p>Search, read, write and review in one run, with every source listed so you can check the work.</p></div>
      <div class="foot-col"><h5>Pipeline</h5><a href="#how" target="_self">Search agent</a><a href="#how" target="_self">Reader agent</a><a href="#how" target="_self">Writer</a><a href="#how" target="_self">Critic</a></div>
      <div class="foot-col"><h5>Built with</h5><span>LangChain</span><span>Groq</span><span>Tavily</span><span>Streamlit</span></div>
    </div>
    <div class="foot-bar"><span>© {datetime.now().year} Multi-Agent Research System</span><span>Reports can contain errors. Check the sources.</span></div></div>"""),
    unsafe_allow_html=True,
)