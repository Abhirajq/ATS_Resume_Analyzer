# 🤖 AI Resume & JD Optimizer

**Intelligent Tool for Maximizing Resume ATS (Applicant Tracking System) Score and Skill Alignment.**

This project is a Streamlit-based application designed to help job seekers optimize their resumes by comparing them against a target Job Description (JD). It provides an ATS compatibility score, detailed keyword analysis, extracted skills, and simulated AI feedback, backed by a learning database.

## ✨ Key Features

  * **ATS Score Calculation:** Uses TF-IDF (Term Frequency–Inverse Document Frequency) to accurately measure the keyword match percentage between the Resume and JD.
  * **Intelligent Keyword Matching:** Provides a list of **matched keywords** and critical **missing keywords** derived from the Job Description.
  * **Dynamic Skill Learner (NEW):** The system extracts key skills from every analyzed JD and permanently stores them in the database, continuously improving the accuracy of skill detection in future resume analyses.
  * **Simulated AI Feedback:** Generates constructive, rule-based feedback on the resume content and structure.
  * **Data Visualization Dashboard:** Uses Plotly to visualize historical analysis trends, average ATS scores, top missing keywords, and user feedback sentiment.
  * **Streamlit UI:** Provides a clean, modern, and easy-to-use web interface for instant analysis.

## ⚙️ Technical Stack

  * **Frontend/App Framework:** Streamlit
  * **Core Languages:** Python (3.8+)
  * **Data Processing:** `nltk`, `scikit-learn` (for TF-IDF), `TextBlob`
  * **Document Handling:** `PyMuPDF` (`fitz`), `python-docx`
  * **Database:** SQLite3 (File-Based Persistence)

## 📂 Project Structure

```
.
├── app.py                     # Main Streamlit application and analysis execution
├── dashboard.py               # Historical insights and visualization dashboard
├── database_manager.py        # Handles SQLite connection, logging, and data persistence
├── requirements.txt           # List of all Python dependencies
└── src/
    ├── extract_text.py        # PDF/DOCX file content extraction
    ├── keyword_match.py       # Core logic for ATS scoring and keyword extraction (TF-IDF)
    ├── ml_model.py            # Simulated AI feedback and simple prediction models
    └── skill_extractor.py     # Rule-based skill detection enhanced by JD-learned data
```

## 🚀 Getting Started

Follow these steps to set up and run the project locally.

### Prerequisites

You need **Python 3.8+** installed on your system.

### 1\. Clone the Repository

```bash
git clone [YOUR_REPOSITORY_URL]
cd [Your_Project_Name]
```

### 2\. Set up Virtual Environment (Recommended)

```bash
python -m venv venv
# On Windows
.\venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3\. Install Dependencies

Install all required libraries using the provided `requirements.txt` file.

```bash
pip install -r requirements.txt
```

### 4\. Run the Application

The database (`ai_feedback.db`) will be automatically initialized when you run the main application for the first time.

```bash
streamlit run app.py
```

This will open the Analyzer interface in your web browser.

## 📝 Usage

1.  **Analyze:** Upload your **Resume File** (PDF/DOCX/TXT) and paste the complete **Job Description** text into the boxes.
2.  **View Results:** Click **`🚀 Analyze My Fit`** to instantly see your ATS score, matched/missing keywords, and personalized AI feedback.
3.  **Check Trends:** Run `streamlit run dashboard.py` in a new terminal tab (or navigate to the dashboard page if using a multi-page setup) to see how your analysis data builds up over time.

## 💡 Future Enhancements

  * Integration with a real LLM (e.g., Gemini API) for advanced, nuanced feedback.
  * Implement user authentication to separate analysis history per user.
  * Add a feature to highlight matched and missing keywords directly on the uploaded resume text.

## 🤝 Contribution

This project was developed as a college project. If you have any suggestions or find any bugs, please feel free to open an issue\!

-----

**© G Abhiraj**
**© Koaml Singh**
**© Vandana Bharti**
