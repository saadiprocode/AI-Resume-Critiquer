import streamlit as st
import PyPDF2
import os
from openai import OpenAI
from dotenv import load_dotenv
import base64

# Load API key
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Streamlit page setup
st.set_page_config(page_title="AI Resume Critiquer", page_icon="📃", layout="centered")

# --- Header Section ---
st.markdown(
    """
    <style>
    .title {text-align: center; font-size: 36px; font-weight: bold;}
    .subtitle {text-align: center; font-size: 18px; color: gray;}
    .feedback-box {background-color: #f8f9fa; padding: 20px; border-radius: 12px; margin-top: 20px;}
    .stButton>button {background-color:#4CAF50; color:white; font-size:16px; border-radius:8px; padding:10px 20px;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="title">📃 AI Resume Critiquer</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Upload your resume and get <b>AI-powered insights</b> to improve it 🚀</div>', unsafe_allow_html=True)

st.markdown("---")

# --- File Upload & Input Section ---
uploaded_file = st.file_uploader("📂 Upload your resume (PDF or TXT)", type=["pdf", "txt"])
job_role = st.text_input("🎯 Enter the job role you're targeting (optional)")
analyze = st.button("🚀 Analyze Resume")


# --- File Handling Functions ---
def extract_text_from_pdf(file):
    pdf_reader = PyPDF2.PdfReader(file)
    text = ""
    for page in pdf_reader.pages:
        content = page.extract_text()
        if content:
            text += content + "\n"
    return text.strip()

def extract_text_from_file(uploaded_file):
    uploaded_file.seek(0)
    if uploaded_file.type == "application/pdf":
        return extract_text_from_pdf(uploaded_file)
    else:
        return uploaded_file.read().decode("utf-8").strip()

# --- Main Logic ---
if analyze:
    if uploaded_file is None:
        st.warning("⚠️ Please upload a resume file before analyzing.")
    else:
        try:
            file_content = extract_text_from_file(uploaded_file)

            if not file_content:
                st.error("❌ Could not extract any text from the file.")
                st.stop()

            # AI Prompt
            prompt = f"""
            Please analyze this resume and provide constructive feedback. Focus on:
            1. Content clarity and impact
            2. Skills presentation
            3. Experience descriptions
            4. Specific improvements for {job_role if job_role else 'general job applications'}

            Resume content:
            {file_content}

            Provide your analysis in a structured format with clear recommendations.
            """

            client = OpenAI(api_key=OPENAI_API_KEY)

            with st.spinner("⏳ Analyzing your resume..."):
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are an expert resume reviewer with years of HR and recruitment experience."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.7,
                    max_tokens=800,
                )

            feedback = response.choices[0].message.content

            # Display Feedback
            st.success("✅ Analysis Complete!")
            st.markdown("### 📊 Resume Feedback")
            st.markdown(f"<div class='feedback-box'>{feedback}</div>", unsafe_allow_html=True)

            # Download Button
            b64 = base64.b64encode(feedback.encode()).decode()
            href = f'<a href="data:file/txt;base64,{b64}" download="resume_feedback.txt">📥 Download Feedback</a>'
            st.markdown(href, unsafe_allow_html=True)

        except Exception as e:
            st.error(f"⚠️ An error occurred: {str(e)}")

# --- Example Section ---
if not uploaded_file:
    st.markdown("---")
    st.info("💡 Tip: Upload a PDF or TXT resume to get started. Here's an example section I can analyze:")
    st.code("""
John Doe
Software Engineer | Python | Machine Learning

Experience:
- Built ML models for email classification with 90% accuracy
- Developed REST APIs using FastAPI

Skills:
Python, SQL, TensorFlow, FastAPI, Git
""", language="markdown")
