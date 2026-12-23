import streamlit as st

from cvmate.cv_builder import build_cv

st.set_page_config(page_title="CV Builder", page_icon="📄")
st.title("CV Builder")
st.caption("A simple one-column CV. Start a line with - to make a bullet point.")

data = {
    "name": st.text_input("Full name"),
    "contact": st.text_input("Contact line (city, phone, email, links)"),
    "summary": st.text_area("Professional summary"),
    "skills": st.text_area("Technical skills"),
    "projects": st.text_area("Projects", height=200),
    "experience": st.text_area("Experience", height=150),
    "education": st.text_area("Education"),
}

if data["name"].strip():
    st.download_button(
        "Download Word file",
        data=build_cv(data),
        file_name="CV.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
else:
    st.info("Enter your name to enable the download.")
    