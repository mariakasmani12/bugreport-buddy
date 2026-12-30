"""Streamlit user interface for BugReport Buddy."""

import os
import time

import streamlit as st
from dotenv import load_dotenv

from buddy import DEFAULT_MODEL, MAX_CHARS, BuddyError, generate_report, to_markdown

COOLDOWN_SECONDS = 7  # protects the free-tier rate limit


def setting(name, default=""):
    """Read from .env locally, or from Streamlit secrets when deployed."""
    if os.getenv(name):
        return os.getenv(name)
    try:
        return st.secrets[name]
    except (KeyError, FileNotFoundError):
        return default


load_dotenv()
st.set_page_config(page_title="BugReport Buddy", page_icon="🐞")
st.title("🐞 BugReport Buddy")
st.write("Describe a problem in English, Urdu or Roman Urdu. "
         "You get a bug report with severity and test cases.")
st.caption("Please do not type real passwords or personal details. "
           "The app hides common ones, but it cannot catch everything.")

examples = {
    "Choose an example...": "",
    "Login problem": "login not working!! I press the button and nothing happens",
    "Roman Urdu": "payment 2 dafa cut ho gayi hai lekin order sirf aik bana hai",
    "Not a bug": "please add dark mode, it would look nice",
}
choice = st.selectbox("Try an example", list(examples))
text = st.text_area("Your complaint", value=examples[choice], height=150, max_chars=MAX_CHARS)

if st.button("Create bug report", type="primary"):
    wait = COOLDOWN_SECONDS - (time.time() - st.session_state.get("last_call", 0))
    if wait > 0:
        st.warning(f"Please wait {int(wait) + 1} seconds before the next report.")
    else:
        st.session_state.pop("report", None)
        try:
            with st.spinner("Writing your report..."):
                st.session_state["report"] = generate_report(
                    text, setting("GEMINI_API_KEY"), setting("GEMINI_MODEL", DEFAULT_MODEL))
            st.session_state["last_call"] = time.time()
        except BuddyError as error:
            st.error(str(error))

report = st.session_state.get("report")
if report:
    if not report["is_bug"]:
        st.info(f"This does not look like a bug. {report['reason']}")
    else:
        markdown = to_markdown(report)
        st.download_button("Download report (.md)", markdown, file_name="bug_report.md")
        # st.text/st.code show model output literally, so it cannot inject links or images
        st.code(markdown, language="markdown", wrap_lines=True)
        st.caption("AI can be wrong. Check the severity and steps before you file this.")
