
import re
from src.database_manager import DatabaseManager 

# --- INITIALIZATION: Combine base skills with learned skills ---

# Basic skills list — expand as needed (Fallback/Core skills)
_BASE_SKILLS_DB = [
    "python", "java", "c++", "c", "javascript", "react", "node", "django", "flask",
    "sql", "mongodb", "pandas", "numpy", "tensorflow", "pytorch", "machine learning",
    "deep learning", "nlp", "data analysis", "excel", "aws", "docker", "kubernetes",
]

# Initialize DB connection and fetch JD skills
try:
    db_manager = DatabaseManager()
    # Fetch up to 1000 top skills learned from JDs
    custom_jd_skills = db_manager.fetch_jd_skills(limit=1000) 
except Exception:
    custom_jd_skills = []
    
# Combine base skills with historically seen JD skills for better coverage
_SKILLS_DB = sorted(list(set(_BASE_SKILLS_DB + custom_jd_skills)))

# --- EXTRACTION FUNCTION ---

def extract_skills_from_text(text: str):
    text = (text or "").lower()
    found = []
    for skill in _SKILLS_DB:
        # whole word match
        if re.search(r"\b" + re.escape(skill) + r"\b", text):
            found.append(skill)
    return sorted(set(found))