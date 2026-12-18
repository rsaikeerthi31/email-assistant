"""Streamlit UI for the Email Assistant.  Run with:  streamlit run app.py"""

import os
from pathlib import Path

import streamlit as st
from groq import APIConnectionError, APIStatusError, AuthenticationError
from dotenv import load_dotenv
from langchain_core.exceptions import OutputParserException

load_dotenv()

SAMPLES_DIR = Path(__file__).parent / "samples"

st.set_page_config(page_title="Email Assistant", page_icon="✉️", layout="wide")
st.title("✉️ Email Assistant")

if not os.getenv("GROQ_API_KEY"):
    st.error("GROQ_API_KEY is not set. Add it to the .env file and restart the app.")
    st.stop()

# Imported after the key check: the Groq client refuses to start without a key.
from chains import MODEL_NAME, process_email  # noqa: E402

st.caption(
    f"Summarizes an email and drafts replies using LangChain + Groq ({MODEL_NAME}). "
    "Nothing is ever sent — you copy the draft you like."
)

# ---------------------------------------------------------------- Input
st.subheader("1. Provide the email")
source = st.radio("Input method", ["Paste text", "Upload .txt", "Use a sample"], horizontal=True)

email_text = ""
if source == "Paste text":
    email_text = st.text_area("Email content", height=250, placeholder="Paste the email here...")
elif source == "Upload .txt":
    uploaded = st.file_uploader("Choose a .txt file", type=["txt"])
    if uploaded is not None:
        email_text = uploaded.read().decode("utf-8", errors="replace")
        st.text_area("File content", email_text, height=250, disabled=True)
else:
    samples = sorted(SAMPLES_DIR.glob("*.txt"))
    choice = st.selectbox("Sample email", samples, format_func=lambda p: p.stem.replace("_", " "))
    if choice:
        email_text = choice.read_text(encoding="utf-8")
        st.text_area("Sample content", email_text, height=250, disabled=True)

# ---------------------------------------------------------------- Run
if st.button("Analyze email", type="primary", disabled=not email_text.strip()):
    with st.spinner("Reading the email and drafting replies..."):
        try:
            st.session_state.result = process_email(email_text.strip())
        except AuthenticationError:
            st.error("The API key was rejected. Check GROQ_API_KEY in .env.")
        except APIConnectionError:
            st.error("Could not reach the Groq API. Check your internet connection.")
        except APIStatusError as e:
            st.error(f"Groq API error ({e.status_code}): {e.message}")
        except OutputParserException:
            st.error("The model's reply drafts were not valid JSON. Please try again.")

# ---------------------------------------------------------------- Output
result = st.session_state.get("result")
if result:
    st.divider()
    st.subheader("2. Email summary")
    st.markdown(result["summary"])

    st.subheader("3. Reply drafts")
    replies = result["replies"]
    tabs = st.tabs(["Professional", "Friendly", "Short and concise"])
    for tab, key in zip(tabs, ["professional", "friendly", "concise"]):
        with tab:
            st.code(replies.get(key, "(not generated)"), language=None, wrap_lines=True)
    st.caption("Use the copy icon on a draft, then paste it into your email client.")
