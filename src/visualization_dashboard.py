import sys
from pathlib import Path

# Make the repository root importable, so "src.*" imports work with: streamlit run src/<page>.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px
from src.insight_analyzer import InsightAnalyzer
from src.database_manager import fetch_recent_interactions

st.set_page_config(page_title="Resume Analysis Dashboard", page_icon="📊", layout="wide")
st.title("📊 AI Resume Analyzer Dashboard")

# Show recent interactions table
try:
    rows = fetch_recent_interactions(limit=20)
    column_names = ['query', 'response', 'feedback', 'created_at'] 
    inter_df = pd.DataFrame(rows, columns=column_names) # Convert rows to DataFrame
except Exception as e:
    st.error(f"Error fetching interaction logs: {e}")
    inter_df = pd.DataFrame()

if inter_df.empty:
    st.info("No interaction logs yet. Run some analyses from the app.")
else:
    st.subheader("Recent Interaction Logs")
    # Truncate query and response for cleaner dashboard view
    inter_df['query'] = inter_df['query'].str[:50] + '...'
    inter_df['response'] = inter_df['response'].str[:50] + '...'
    st.dataframe(inter_df.head(20), use_container_width=True)

# Insights
st.markdown("---")
st.header("🤖 AI Insight & Trend Analytics")

ia = InsightAnalyzer()
insights = ia.generate_insights()

# Top missing keywords
kw = insights["keyword_trends"]
if kw:
    df_kw = pd.DataFrame(list(kw.items()), columns=["keyword", "frequency"])
    fig_kw = px.bar(df_kw, x="keyword", y="frequency", color="frequency", title="Top Missing Keywords")
    st.plotly_chart(fig_kw, use_container_width=True)
else:
    st.info("No keyword trend data available yet.")

# Score trend
trend_df = insights["score_trend"]
if not trend_df.empty:
    fig_trend = px.line(trend_df, x="date", y="avg_score", markers=True, title="Average ATS Score Over Time")
    st.plotly_chart(fig_trend, use_container_width=True)
else:
    st.info("No score trend data available yet.")

# Sentiment
sent = insights["sentiment"]
if sum(sent.values()) > 0:
    fig_sent = px.pie(names=list(sent.keys()), values=list(sent.values()), title="Feedback Sentiment")
    st.plotly_chart(fig_sent, use_container_width=True)
else:
    st.info("No feedback sentiment data available yet.")
