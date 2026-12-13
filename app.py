import streamlit as st
from google.genai import errors

from cvmate.config import get_client
from cvmate.cv_data import load_cv
from cvmate.retrieval import build_index
from cvmate.generation import answer_question, write_cover_letter

st.set_page_config(page_title="CVMate", page_icon="📄")


@st.cache_resource
def setup():
    client = get_client()
    chunks, motivation = load_cv()
    vectors = build_index(client, chunks)
    return client, chunks, motivation, vectors


client, chunks, motivation, vectors = setup()

st.title("CVMate")
st.caption("Answers and cover letters built only from facts in your CV.")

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
                        client, question, job_description, chunks, vectors, motivation
                    )
                else:
                    excerpts, text = write_cover_letter(
                        client, job_description, chunks, vectors, motivation,
                        company=company or "the company",
                    )
            st.subheader("Result")
            st.write(text)
            st.warning("AI can paraphrase loosely or over-claim. Read it carefully before sending.")
            with st.expander("CV excerpts used"):
                for e in excerpts:
                    st.write("- " + e)
        except errors.ClientError as e:
            st.error("The API refused the request, probably the free daily limit. Try again later.")
            st.caption(str(e)[:200])
            