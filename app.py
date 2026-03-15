import os
import streamlit as st
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.document_loaders import PyPDFLoader
import tempfile

# Load API key from .env
load_dotenv()

st.title("🧠 AI Resume Analyzer")

uploaded = st.file_uploader("Upload Resume (PDF)", type="pdf")
job_role = st.text_input("Target Job Role")

if uploaded and job_role:

    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded.read())
        temp_path = tmp.name

    # Load PDF
    loader = PyPDFLoader(temp_path)
    docs = loader.load()

    resume_text = ""
    for d in docs:
        resume_text += d.page_content + "\n"

    # Initialize OpenRouter LLM
    llm = ChatOpenAI(
        model="openai/gpt-4o-mini",
        base_url="https://openrouter.ai/api/v1",
        api_key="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",
        temperature=0,
        default_headers={
            "HTTP-Referer": "http://localhost:8501",
            "X-Title": "AI Resume Analyzer"
        }
    )

    # Create Prompt
    prompt = f"""
You are an expert HR recruiter.

Analyze this resume for the job role: {job_role}

Resume:
{resume_text}

Provide:
- Skills detected
- Match percentage (0-100%)
- Missing skills for {job_role}
- Key improvements
- ATS score out of 100

Format the output clearly using bullet points.
"""

    # Invoke model
    with st.spinner("Analyzing resume..."):
        response = llm.invoke(prompt)

    st.subheader("📊 Resume Analysis")
    st.write(response.content)

    # Delete temp file
    os.unlink(temp_path)