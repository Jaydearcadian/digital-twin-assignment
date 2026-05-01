"""
Streamlit UI for the Digital Twin AI Agent.

Run with:
    streamlit run app.py
"""

import streamlit as st
from dotenv import load_dotenv

from digital_twin.agent import run_agent
from digital_twin.rag.store import rebuild_collection
from digital_twin.tools.github_scraper import ingest_github_to_knowledge

load_dotenv()

st.set_page_config(page_title="Digital Twin", page_icon="🧠", layout="centered")

st.title("🧠 Digital Twin")
st.caption("Ask questions about this person's background, skills, and experience.")


def init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []


def main():
    init_session()

    with st.sidebar:
        st.header("🗂 Knowledge Sources")

        github_user = st.text_input("GitHub username", value="Jaydearcadian")
        if st.button("📥 Ingest from GitHub", use_container_width=True):
            with st.spinner(f"Scraping {github_user}'s GitHub..."):
                result = ingest_github_to_knowledge(github_user)
            st.success(result)
            with st.spinner("Rebuilding knowledge base..."):
                rebuild_collection()
            st.success("Knowledge base rebuilt with GitHub data!")

        st.divider()

        if st.button("🔄 Rebuild Knowledge Base", use_container_width=True):
            with st.spinner("Rebuilding..."):
                rebuild_collection()
            st.success("Knowledge base rebuilt!")

        st.divider()
        st.markdown("### How it works")
        st.markdown(
            """
        1. Edit `knowledge/*.txt` or ingest from GitHub
        2. Rebuild the knowledge base
        3. Ask questions — the agent retrieves relevant context and answers
        """
        )
        st.caption("Powered by LiteLLM + ChromaDB")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Ask a question..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = run_agent(prompt, st.session_state.messages[:-1])
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})


if __name__ == "__main__":
    main()
