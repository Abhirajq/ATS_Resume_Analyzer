import pandas as pd
from textblob import TextBlob
from collections import Counter
from src.database_manager import DatabaseManager # Corrected to use the class

class InsightAnalyzer:
    def __init__(self, db_path=None):
        # DatabaseManager is now a class, not a module
        self.db = DatabaseManager(db_path) if db_path else DatabaseManager()

    def keyword_trends(self, top_n=10):
        df = self.db.fetch_all_analysis()
        if df.empty:
            return {}
        all_missing = []
        for val in df["missing_keywords"].dropna().astype(str):
            # missing_keywords stored as comma separated
            pieces = [p.strip() for p in val.split(",") if p.strip()]
            all_missing.extend(pieces)
        return dict(Counter(all_missing).most_common(top_n))

    def score_trend_df(self):
        df = self.db.fetch_all_analysis()
        if df.empty:
            return pd.DataFrame(columns=["date", "avg_score"])
        df["created_at"] = pd.to_datetime(df["created_at"])
        trend = df.groupby(df["created_at"].dt.date)["score"].mean().reset_index()
        trend.columns = ["date", "avg_score"]
        return trend

    def feedback_sentiment(self):
        df = self.db.fetch_all_analysis()
        if df.empty:
            return {"positive": 0, "neutral": 0, "negative": 0}
        sentiments = {"positive": 0, "neutral": 0, "negative": 0}
        for text in df["feedback"].dropna().astype(str):
            polarity = TextBlob(text).sentiment.polarity
            if polarity > 0.1:
                sentiments["positive"] += 1
            elif polarity < -0.1:
                sentiments["negative"] += 1
            else:
                sentiments["neutral"] += 1
        return sentiments

    def generate_insights(self):
        return {
            "keyword_trends": self.keyword_trends(),
            "score_trend": self.score_trend_df(),
            "sentiment": self.feedback_sentiment(),
        }
