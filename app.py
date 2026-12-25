import importlib.util
import os

import streamlit as st
from google.genai import errors

from cvmate.config import get_client
from cvmate.cv_data import load_cv
from cvmate.retrieval import build_index
from cvmate.retrievers import QdrantRetriever
from cvmate.generation import answer_question, write_cover_letter

from cvmate.chunker import chunk_cv
from cvmate.cv_reader import CVReadError, extract_text

st.set_page_config(page_title="CVMate", page_icon="📄")


@st.cache_resource
def setup(api_key):
    client = get_client(api_key)
    chunks, motivation = load_cv()
    retriever = QdrantRetriever(client, chunks, build_index(client, chunks))
    return client, chunks, motivation, retriever


st.title("CVMate")
st.caption("Answers and cover letters built only from facts in your CV.")

using_sample = importlib.util.find_spec("data.my_cv") is None
if using_sample:
    st.info(
        "Demo mode: this app starts with a made-up sample CV (Sara Example). "
        "Upload your own CV below to use it instead."
    )

user_key = st.sidebar.text_input(
    "Gemini API key",
    type="password",
    help="Free keys are available in Google AI Studio. This app does not write your key to disk.",
)
api_key = user_key or os.getenv("GEMINI_API_KEY")

if not api_key:
    st.info("Enter your Gemini API key in the sidebar to start.")
    st.stop()

try:
    client, chunks, motivation, retriever = setup(api_key)
except errors.APIError as e:
    st.error(f"Could not start (code {getattr(e, 'code', 'unknown')}). Check that the API key is valid.")
    st.stop()

uploaded = st.file_uploader("Upload your CV (optional, max 5 MB)", type=["pdf", "docx", "txt"])
st.caption("The CV text is sent to Google using your key. Email and phone are removed first.")

if uploaded and st.button("Use this CV"):
    try:
        with st.spinner("Reading your CV..."):
            cv_text = extract_text(uploaded.getvalue(), uploaded.name)
            new_chunks, warnings = chunk_cv(client, cv_text)
            if new_chunks:
                new_retriever = QdrantRetriever(client, new_chunks, build_index(client, new_chunks))
                st.session_state["cv"] = (new_chunks, new_retriever, warnings)
            else:
                st.error("No usable information was found in this file.")
    except CVReadError as e:
        st.error(str(e))
    except (errors.APIError, ValueError):
        st.error("Could not process the CV. Try again later.")

if "cv" in st.session_state:
    chunks, retriever, warnings = st.session_state["cv"]
    retriever.client = client
    motivation = st.text_area("Why this field? (optional, in your own words)")
    st.success(f"Using your uploaded CV ({len(chunks)} chunks).")
    with st.expander("What the app understood from the CV"):
        for c in chunks:
            st.write(f"**{c['type']}**: {c['text']}")
        for w in warnings:
            st.warning(w)

job_description = st.text_area("Paste the job description", height=200)
mode = st.radio("What do you need?", ["Answer a question", "Write a cover letter"])

if mode == "Answer a question":
    question = st.text_input("Application question", value="Why do you want this job?")
else:
    company = st.text_input("Company name (optional)", value="")

if st.button("Generate"):
    if not job_description.strip():
        st.warning("Please paste a job description first.")
    else:
        try:
            with st.spinner("Writing..."):
                if mode == "Answer a question":
                    excerpts, text = answer_question(
                        client, question, job_description, retriever, motivation
                    )
                else:
                    excerpts, text = write_cover_letter(
                        client, job_description, retriever, motivation,
                        company=company or "the company",
                    )
            st.subheader("Result")
            st.write(text)
            st.warning("AI can paraphrase loosely or over-claim. Read it carefully before sending.")
            with st.expander("CV excerpts used"):
                for e in excerpts:
                    st.write("- " + e)
        except errors.APIError as e:
            code = getattr(e, "code", "unknown")
            st.error(
                f"The API request failed (code {code}). A 429 usually means the "
                "free daily limit was reached; a 503 means Google is busy. "
                "Try again later."
            )
            