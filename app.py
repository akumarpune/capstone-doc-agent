import streamlit as st
from src.loaders import load_document
from src.vector_store import index_document
from src.retriever import retrieve
from src.rag import answer_question
from src.agents.graph import run_agents
from src.tables import load_tables
import logging
from src.guardrails import check_question
import os

MAX_FILE_SIZE_MB = 10
st.title("Capstone Doc-Agent : File Uploader")
password = os.getenv("APP_PASSWORD")
if password and st.text_input("Password", type="password") != password:
    st.stop()
    
st.write("Welcome!")
files = st.file_uploader(
    "Upload documents",
    type=["pdf", "txt", "csv", "xlsx"],
    accept_multiple_files=True,
)


valid_files = []
for f in files or []:
    if f.size == 0:
        st.error(f"{f.name} is empty.")
    elif f.size > MAX_FILE_SIZE_MB * 1024 * 1024:
        st.error(f"{f.name} is larger than {MAX_FILE_SIZE_MB} MB.")
    else:
        try:
            records = load_document(f.name, f.getvalue())
            with st.spinner(f"Indexing {f.name}..."):
                count = index_document(f.name, f.getvalue(), records)
        except Exception as e:
            logging.exception("Question failed")
            st.error("Something went wrong. Please try again.")
        else:
            valid_files.append(f)
            st.success(f"{f.name}: {count} chunk(s) indexed.")
            with st.expander(f"Preview {f.name}"):
                st.text(records[0]["location"])
                st.text(records[0]["text"][:1000])

question = st.text_input("Ask a question about your documents", max_chars=500)


if st.button("Ask"):
    if not valid_files:
        st.warning("Upload at least one document first.")
    elif check_question(question):
        st.warning(check_question(question))
    elif st.session_state.get("asked", 0) >= 20:
        st.warning("Question limit reached for this session.")
    else:
        sources = [f.name for f in valid_files]
        try:
            with st.spinner("Thinking..."):
                tables = {}
                for f in valid_files:
                    tables.update(load_tables(f.name, f.getvalue()))
                result = run_agents(question, sources, tables)
                answer, hits = result["answer"], result["hits"]
        except Exception as e:
            st.error(f"Could not get an answer: {e}")
        else:
            st.session_state["asked"] = st.session_state.get("asked", 0) + 1
            st.subheader("Answer")
            with st.expander("Agent steps"):
                for step in result["trace"]:
                    st.write(step)
            st.markdown(answer.replace("$", "\\$"))  # show $ as text
            with st.expander("Sources used"):
                for i, hit in enumerate(hits, start=1):
                    st.markdown(f"**[{i}] {hit['source']}**, {hit['location']}")
                    st.text(hit["text"])