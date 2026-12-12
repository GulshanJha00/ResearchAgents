import re
from datetime import datetime

import streamlit as st

from agent import (
    built_search_agent,
    built_reader_agent,
    writer_chain,
    critic_chain,
)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Multi-Agent Research System",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 Multi-Agent Research System")
st.caption("Search agent → Reader agent → Writer → Critic")

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("About")
    st.markdown(
        """
**Pipeline**
1. 🔍 **Search agent** finds sources (Tavily)
2. 📖 **Reader agent** scrapes the best URL
3. ✍️ **Writer** drafts a structured report
4. 🧐 **Critic** scores and reviews it
        """
    )
    st.divider()
    if st.button("🗑️ Clear results", use_container_width=True):
        st.session_state.pop("result", None)
        st.rerun()

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def run_pipeline(topic: str) -> dict:
    """Runs the same 4 steps as pipeline.py, but reports progress to the UI."""
    state = {"topic": topic}

    with st.status("Running research pipeline...", expanded=True) as status:
        # Step 1 - Search
        st.write("🔍 **Step 1** – Search agent is working...")
        search_agent = built_search_agent()
        search_result = search_agent.invoke(
            {
                "messages": [
                    ("user", f"Find recent, reliable and detailed information about: {topic}")
                ]
            }
        )
        state["search_result"] = search_result["messages"][-1].content

        # Step 2 - Read
        st.write("📖 **Step 2** – Reader agent is scraping the best source...")
        reader_agent = built_reader_agent()
        reader_result = reader_agent.invoke(
            {
                "messages": [
                    (
                        "user",
                        f"Based on the following search results about '{topic}', "
                        f"pick the most relevant URL and scrape it for deeper content.\n\n"
                        f"Search Results:\n {state['search_result'][:800]}",
                    )
                ]
            }
        )
        state["scraped_content"] = reader_result["messages"][-1].content

        # Step 3 - Write
        st.write("✍️ **Step 3** – Writer is drafting the report...")
        research_combined = (
            f"SEARCH RESULTS : \n {state['search_result']} \n\n"
            f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
        )
        state["report"] = writer_chain.invoke(
            {"topic": topic, "research": research_combined}
        )

        # Step 4 - Critic
        st.write("🧐 **Step 4** – Critic is reviewing the report...")
        state["feedback"] = critic_chain.invoke({"report": state["report"]})

        status.update(label="Research complete ✅", state="complete", expanded=False)

    state["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    return state


def extract_score(feedback: str):
    match = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", feedback)
    return match.group(1) if match else None


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------
with st.form("research_form"):
    topic = st.text_input(
        "Research topic",
        placeholder="e.g. Latest advances in solid-state batteries",
    )
    submitted = st.form_submit_button("🚀 Start research", type="primary")

if submitted:
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        try:
            st.session_state["result"] = run_pipeline(topic.strip())
        except Exception as e:
            st.error(f"Pipeline failed: {e}")

# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
result = st.session_state.get("result")

if result:
    st.divider()
    st.subheader(f"Results for: {result['topic']}")

    score = extract_score(result["feedback"])
    col1, col2 = st.columns([1, 3])
    col1.metric("Critic score", f"{score}/10" if score else "N/A")
    col2.caption(f"Generated on {result['created_at']}")

    tab_report, tab_feedback, tab_search, tab_scrape = st.tabs(
        ["📄 Report", "🧐 Critic feedback", "🔍 Search results", "📖 Scraped content"]
    )

    with tab_report:
        st.markdown(result["report"])
        st.download_button(
            "⬇️ Download report (.md)",
            data=result["report"],
            file_name="research_report.md",
            mime="text/markdown",
        )

    with tab_feedback:
        st.markdown(result["feedback"])

    with tab_search:
        st.text(result["search_result"])

    with tab_scrape:
        st.markdown(result["scraped_content"])