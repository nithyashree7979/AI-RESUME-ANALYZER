import streamlit as st
import PyPDF2
import io
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="centered")
st.title("AI Resume Analyzer")
st.markdown("Upload your resume in PDF or TXT format to get a quick, focused analysis.")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

uploaded_file = st.file_uploader("Upload your resume (PDF or TXT)", type=["pdf", "txt"])
job_role = st.text_input("Enter the job role you are targeting (optional):")
analyze = st.button("Analyze Resume")

def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text()
    return text

def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        return extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
    return uploaded_file.read().decode("utf-8")

if analyze and uploaded_file:
    try:
        file_content = extract_text_from_file(uploaded_file)

        if not file_content.strip():
            st.error("The uploaded file is empty.")
            st.stop()

        prompt = f"""
        Analyze the following resume and provide a **short, crisp summary** (maximum 5-7 bullet points).

        Focus only on:
        - Strengths
        - Weaknesses
        - 1-2 key improvement suggestions specific to {job_role if job_role else 'general job applications'}.

        Avoid long paragraphs or repetition.

        Resume content:
        {file_content}
        """

        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a concise and expert resume reviewer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,   # makes it more focused and less verbose
            max_tokens=500     # limits output length
        )

        st.markdown("### 🔍 Quick Resume Analysis")
        st.markdown(response.choices[0].message.content.strip())

    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
