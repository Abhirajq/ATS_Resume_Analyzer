import sys
from pathlib import Path

# Make the repository root importable, so "src.*" imports work with: streamlit run src/<page>.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
from src.ml_model import generate_ai_feedback # Reusing the basic feedback model

st.set_page_config(page_title="AI Chat Assistant", page_icon="💬")
st.title("💬 AI Chat Assistant")

st.markdown("Paste your resume section, project description, or a quick question here. The assistant will provide instant, personalized feedback.")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "assistant", "content": "Hello! Paste your resume text, bullet points, or any career question, and I'll analyze it for you."}
    ]

# Display chat messages from history
for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input handler
if prompt := st.chat_input("Ask for feedback on a bullet point, project summary, etc."):
    
    # 1. Display user message
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Get AI response (using your existing logic)
    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            # Use the existing feedback model
            ai_response = generate_ai_feedback(prompt) 
            st.markdown(ai_response)

    # 3. Store AI response
    st.session_state["messages"].append({"role": "assistant", "content": ai_response})