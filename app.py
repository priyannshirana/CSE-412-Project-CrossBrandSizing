# Entry point for NoGuess. It lists every page and runs the one the user is on.
# Run the app with:  streamlit run app.py

import streamlit as st

st.set_page_config(page_title="NoGuess", page_icon="👕", layout="wide")

# Streamlit always puts a chat avatar before the text. For the user's messages,
# flip the order so the person icon comes after the text, like a typical chat.
st.html(
    """
    <style>
    [data-testid="stChatMessage"]:has([aria-label="Chat message from user"]) {
        flex-direction: row-reverse;
    }
    </style>
    """
)

# Every page in the app. To add a page, create its file in pages/ and add it here.
pages = [
    st.Page("pages/home.py", title="NoGuess", default=True),
    st.Page("pages/login.py", title="Log in | NoGuess"),
    st.Page("pages/find_your_size.py", title="Ask | NoGuess"),
    st.Page("pages/browse_size_charts.py", title="Browse | NoGuess"),
    st.Page("pages/compare_brands.py", title="Compare | NoGuess"),
    st.Page("pages/search_history.py", title="History | NoGuess"),
    st.Page("pages/profile.py", title="Profile | NoGuess"),
]

# position="hidden" because each page draws our own top bar (see common.py)
current_page = st.navigation(pages, position="hidden")
current_page.run()
