import os
import streamlit as st
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.document_loaders import PyPDFLoader
import tempfile

# -------------------------------
# Load environment variables
# -------------------------------
load_dotenv()  # loads .env file

api_key = os.getenv("OPENROUTER_API_KEY")  # retrieve key from .env

if not api_key:
    st.error("❌ API Key not found. Please check your .env file.")
    st.stop()

# -------------------------------
# Streamlit UI
# -------------------------------
st.title("🎓 AI Certificate Authenticity Analyzer")

uploaded = st.file_uploader("Upload Certificate (PDF)", type="pdf")
certificate_type = st.text_input("Certificate Type (Example: Internship, Course Completion, Degree, etc.)")

if uploaded and certificate_type:

    # -------------------------------
    # Save PDF temporarily
    # -------------------------------
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded.read())
        temp_path = tmp.name

    # -------------------------------
    # Load PDF content
    # -------------------------------
    loader = PyPDFLoader(temp_path)
    docs = loader.load()

    certificate_text = ""
    for d in docs:
        certificate_text += d.page_content + "\n"

    # -------------------------------
    # Initialize LLM
    # -------------------------------
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        temperature=0,
        default_headers={
            "HTTP-Referer": "http://localhost:8501",
            "X-Title": "AI Certificate Analyzer"
        }
    )

    # -------------------------------
    # Build Prompt
    # -------------------------------
    prompt = f"""
You are a professional certificate verification officer.

Analyze this {certificate_type} certificate:

{certificate_text}

Check for:
- Presence of organization name
- Registration number or certificate ID
- Official signature or authority mention
- Date format consistency
- Spelling mistakes
- Suspicious formatting patterns

Provide:
1. Extracted Key Details
2. Red Flags (if any)
3. Authenticity Probability (0-100%)
4. Final Verdict (Likely Genuine / Suspicious / Likely Fake)
5. Reasons for your decision

Format output clearly using bullet points.
"""

    # -------------------------------
    # Invoke model
    # -------------------------------
    with st.spinner("Analyzing certificate..."):
        response = llm.invoke(prompt)

    # -------------------------------
    # Show Result
    # -------------------------------
    st.subheader("📊 Certificate Analysis Result")
    st.write(response.content)

    # -------------------------------
    # Delete temporary file
    # -------------------------------
    os.unlink(temp_path)