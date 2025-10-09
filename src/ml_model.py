
import re

def predict_reengagement(score):
    """
    Maps an ATS score (0-100) to a reengagement probability (0.0 - 1.0).
    If invalid input, defaults to 0.5.
    """
    try:
        s = float(score)
    except Exception:
        return 0.5  # fallback for invalid input

    prob = max(0.0, min(1.0, s / 100.0))
    if prob > 0.8:
        prob = min(1.0, prob * 1.02)
    return prob


def generate_ai_feedback(text: str) -> str:
    """
    Generates AI-like feedback for given input text.

    Args:
        text (str): The user's resume or input text.

    Returns:
        str: Constructive feedback string.
    """
    if not text or not isinstance(text, str):
        return "⚠️ Invalid input: Please provide valid text for feedback."

    # Simple rule-based tone (can be replaced with LLM integration)
    length = len(text.split())
    skills = re.findall(r'\b(Python|AI|ML|Data|Project|Leadership|Django|SQL|Java)\b', text, re.I)
    num_skills = len(skills)

    feedback_parts = []

    # Evaluate based on text size
    if length < 50:
        feedback_parts.append("Your description seems quite short — consider adding more details about your experience and impact.")
    elif length < 150:
        feedback_parts.append("Good start! Try to expand on your achievements and include quantifiable outcomes.")
    else:
        feedback_parts.append("Your text has good length and structure. You can refine wording for clarity and conciseness.")

    # Skill analysis feedback
    if num_skills == 0:
        feedback_parts.append("No key technical skills detected — add relevant skills like Python, Machine Learning, or Project Management.")
    elif num_skills < 3:
        feedback_parts.append(f"Detected {num_skills} key skills. Consider highlighting more technical or soft skills to strengthen your profile.")
    else:
        feedback_parts.append("Great! Your skill coverage looks strong and balanced.")

    # Final polish
    feedback_parts.append("✅ Overall: Maintain a clear, confident tone and ensure your writing aligns with job requirements.")

    return "\n\n".join(feedback_parts)
