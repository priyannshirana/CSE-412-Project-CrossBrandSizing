# Entry point for NoGuess. It sets up the top bar and runs the page the user picked.
# Run the app with:  streamlit run app.py

import streamlit as st

st.set_page_config(page_title="NoGuess", page_icon="👕", layout="wide")

# Every page in the app. The order here is the order in the top bar.
home_page = st.Page("pages/home.py", title="NoGuess", default=True)
find_size_page = st.Page("pages/find_your_size.py", title="Find your size")
login_page = st.Page("pages/login.py", title="Log in")

# To add a new page, create its file in pages/ and add it here, for example:
# browse_page = st.Page("pages/browse.py", title="Browse")
pages = [home_page, find_size_page, login_page]

# position="top" puts the links in a bar across the top of every page
current_page = st.navigation(pages, position="top")
current_page.run()
