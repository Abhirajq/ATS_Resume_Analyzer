import sys
from pathlib import Path

# Make the repository root importable, so "src.*" imports work with: streamlit run src/<page>.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
import io
import traceback
import sys

# Attempt to import libraries for PDF and DOCX reading
try:
    import pypdf
    PDF_LIB_AVAILABLE = True
except ImportError:
    PDF_LIB_AVAILABLE = False

try:
    import docx
    DOCX_LIB_AVAILABLE = True
except ImportError:
    DOCX_LIB_AVAILABLE = False

# Import core modules
from src.ml_model import generate_ai_feedback
from src.keyword_match import calculate_ats_score, extract_keywords # Added extract_keywords
from src.skill_extractor import extract_skills_from_text 
from src.database_manager import init_db, save_feedback, log_interaction, fetch_recent_interactions, DatabaseManager

# Initialize database manager and tables when app starts
init_db()
db_manager = DatabaseManager()

st.set_page_config(page_title="AI Resume & JD Analyzer", layout="wide")

st.title("🤖 AI Resume & JD Analyzer")

st.markdown("""
Upload your **Resume/Text** and a target **Job Description (JD)** file below.
Supports `.txt`, `.pdf`, and `.docx`.
""")

# --- HELPER FUNCTION FOR FILE READING (UNCHANGED) ---
def load_text_from_file(uploaded_file):
    """Reads the content of an uploaded file, supporting multiple formats."""
    if uploaded_file is None:
        return "" # Return empty string instead of None for easier checking
    
    file_type = uploaded_file.type
    
    # 1. Plain Text (.txt)
    if file_type == "text/plain":
        stringio = io.StringIO(uploaded_file.getvalue().decode("utf-8"))
        return stringio.read()
    
    # 2. PDF (.pdf)
    elif file_type == "application/pdf":
        if not PDF_LIB_AVAILABLE:
            st.error("Cannot read PDF. Please install `pypdf` (e.g., `pip install pypdf`) or paste the text manually.")
            return ""
        try:
            reader = pypdf.PdfReader(uploaded_file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text
        except Exception as e:
            st.error(f"Error reading PDF file: {e}")
            return ""
            
    # 3. DOCX (.docx)
    elif file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        if not DOCX_LIB_AVAILABLE:
            st.error("Cannot read DOCX. Please install `python-docx` (e.g., `pip install python-docx`) or paste the text manually.")
            return ""
        try:
            doc = docx.Document(uploaded_file)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            st.error(f"Error reading DOCX file: {e}")
            return ""
    
    else:
        st.warning(f"Unsupported file type: {file_type}. Please upload a supported file or paste the text manually.")
        return ""

# --- USER INPUT SECTION (File Uploads) (UNCHANGED) ---
col1, col2 = st.columns(2)
supported_types = ['txt', 'pdf', 'docx']

with col1:
    st.subheader("1. Resume/Text Input")
    resume_file = st.file_uploader("📂 Upload Resume File:", type=supported_types, key='resume_uploader')
    # resume_text_manual = st.text_area("✍️ OR Paste Resume Text Here:", height=200, key='resume_manual')

with col2:
    st.subheader("2. Job Description Input")
    jd_file = None
    jd_text_manual = st.text_area("📄 OR Paste JD Text Here:", height=200, key='jd_manual')


if st.button("🔍 Analyze"):
    
    # Prioritize file content, fall back to manual text area
    final_resume_text = load_text_from_file(resume_file) # or resume_text_manual
    final_jd_text = jd_text_manual
    
    if final_resume_text.strip() and final_jd_text.strip():
        
        # --- Run Analysis ---
        try:
            # 1. Store JD Skills for future skill extraction
            jd_skills_to_save = extract_keywords(final_jd_text, top_n=50) # Use top 50 TF-IDF keywords
            try:
                db_manager.upsert_jd_skills(jd_skills_to_save)
            except Exception as e:
                st.warning(f"⚠️ Could not save JD skills to database: {e}")
            
            # --- ATS & Keyword Matching ---
            ats_score, matched_keywords, missing_keywords = calculate_ats_score(final_resume_text, final_jd_text)
            
            # --- Rule-based feedback ---
            ai_response = generate_ai_feedback(final_resume_text)

            # --- Skill extraction ---
            extracted_skills = extract_skills_from_text(final_resume_text)
            
            # --- Database Logging ---
            try:
                # 1. Log interaction for history panel
                log_interaction(f"Resume: {final_resume_text[:100]}...", ai_response) 
                
                # 2. Log analysis for dashboard insights
                db_manager.save_analysis(ats_score, matched_keywords, missing_keywords, ai_response)
                
            except Exception as e:
                st.warning(f"⚠️ Could not log analysis data to database: {e}")

            # Keep the result in the session: Streamlit reruns this script on every click,
            # so the feedback form below needs it after the "Analyze" click has passed.
            st.session_state["analysis"] = {
                "resume_text": final_resume_text,
                "score": ats_score,
                "matched": sorted(matched_keywords),
                "missing": sorted(missing_keywords),
                "skills": extracted_skills,
                "feedback": ai_response,
            }

        except Exception as e:
            st.error("⚠️ An error occurred during analysis.")
            st.text(traceback.format_exc())
    else:
        st.warning("Please provide text content for **both** the Resume and Job Description using either file upload or manual paste.")

# --- RESULTS (shown until the next analysis) ---
result = st.session_state.get("analysis")
if result:
    st.subheader("📊 Analysis Results")
    st.metric(label="ATS Score", value=f"{result['score']}%", help="Higher score means better keyword match to the JD.")

    st.subheader("✅ Keyword Analysis")
    st.markdown(f"**Matched Keywords:** {', '.join(result['matched']) or 'None'}")
    st.markdown(f"**Missing Keywords:** {', '.join(result['missing']) or 'None'}")

    st.subheader("🧩 Extracted Skills")
    st.markdown(", ".join(result["skills"]) if result["skills"] else "No skills detected.")

    st.subheader("💬 Feedback")
    st.write(result["feedback"])

    # --- Collect Feedback ---
    st.markdown("---")
    st.subheader("⭐ Rate the Feedback")
    rating = st.slider("How useful was the feedback?", 1, 5, 3, key='feedback_slider')
    if st.button("💾 Save Feedback", key='save_button'):
        try:
            save_feedback(result["resume_text"], result["feedback"], rating)
            st.success("✅ Feedback saved successfully!")
        except Exception as e:
            st.error(f"Error saving feedback: {e}")

# --- HISTORY SECTION (UNCHANGED) ---
st.markdown("---")
st.header("📜 Recent Interactions")

try:
    history = fetch_recent_interactions(limit=10)
    if history:
        # Using pandas for cleaner display
        df_history = pd.DataFrame(history, columns=['Query (Truncated)', 'AI Response', 'Feedback', 'Time'])
        st.dataframe(df_history, use_container_width=True)
    else:
        st.info("No previous interactions found.")
except Exception as e:
    st.warning(f"⚠️ Could not fetch history: {e}")