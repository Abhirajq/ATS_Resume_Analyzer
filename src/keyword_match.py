
import re
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer

nltk.download("stopwords", quiet=True)
_stop_words = set(stopwords.words("english"))

def clean_text(text: str) -> str:
    text = (text or "").lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\d+", " ", text)
    tokens = [t for t in text.split() if t and t not in _stop_words]
    return " ".join(tokens)

def extract_keywords(text: str, top_n: int = 20):
    text = clean_text(text)
    if not text.strip():
        return []
    vectorizer = TfidfVectorizer(max_features=top_n)
    vectorizer.fit([text])
    return list(vectorizer.get_feature_names_out())

def calculate_ats_score(resume_text: str, jd_text: str):
    resume_keywords = set(extract_keywords(resume_text))
    jd_keywords = list(extract_keywords(jd_text))
    if not jd_keywords:
        return 0.0, set(), set()
    matched = resume_keywords.intersection(set(jd_keywords))
    missing = set(jd_keywords) - resume_keywords
    score = (len(matched) / len(jd_keywords)) * 100.0
    return round(score, 2), matched, missing
