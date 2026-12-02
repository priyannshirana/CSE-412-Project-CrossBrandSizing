# Landing page for NoGuess.

import streamlit as st

from common import get_brands, is_logged_in, show_top_bar

show_top_bar(current_page="Home")

st.space("large")

# Hero section
st.title("Know your size at every brand.", anchor=False, text_alignment="center")
with st.container(horizontal=True, horizontal_alignment="center"):
    st.markdown(
        ":gray[Being a medium at one store and a large at another is annoying. "
        "Ask once and get the size that fits.]",
        text_alignment="center",
        width=520,
    )

with st.container(horizontal=True, horizontal_alignment="center"):
    if st.button("Get started", type="primary"):
        # New visitors log in first, people who are already logged in go straight to Ask
        if is_logged_in():
            st.switch_page("pages/find_your_size.py")
        else:
            st.switch_page("pages/login.py")
    if st.button("Browse size charts"):
        st.switch_page("pages/browse_size_charts.py")

st.space("medium")

# Example chat so visitors can see what the app does
with st.container(horizontal=True, horizontal_alignment="center"):
    with st.container(border=True, width=760):
        # The user's message on the right, like the Ask page
        with st.container(horizontal_alignment="right"):
            with st.chat_message("user", avatar=":material/person:", width="content"):
                st.write("I'm a medium at UNIQLO. What should I get at Zara?")
        with st.chat_message("assistant", avatar=":material/checkroom:"):
            st.write(
                "Get a **M**. It's within an inch of your UNIQLO M. "
                "Zara runs small, so go to a **L** if you want it relaxed."
            )

        # Typing a question here works like "Get started"
        first_question = st.chat_input("Ask about a brand or size", key="landing_chat")
        if first_question:
            # Remember the question so the Ask page can answer it after login
            st.session_state["pending_question"] = first_question
            if is_logged_in():
                st.switch_page("pages/find_your_size.py")
            else:
                st.switch_page("pages/login.py")

st.space("large")

# How it works: three short steps side by side.
# The anchor lets the "How it works" link in the top bar scroll here.
st.header("How it works", anchor="how-it-works")
steps = [
    ("Ask", 'Type a question like "I\'m a M at UNIQLO, what should I get at Zara?"'),
    ("We check the charts", "The assistant looks up size charts and fit reviews for each brand."),
    ("Pick your size", "Get a size, the measurements behind it, and how the brand fits."),
]
step_columns = st.columns(len(steps), gap="large")
for number, (column, (title, text)) in enumerate(zip(step_columns, steps), start=1):
    with column:
        st.markdown(f":primary[**{number}**]")
        st.markdown(f"#### {title}", anchors=False)
        st.markdown(f":gray[{text}]")

st.space("medium")
st.divider()

# Brands we have size charts for
st.caption("Size charts for")
with st.container(horizontal=True, horizontal_alignment="distribute"):
    for brand in get_brands():
        st.markdown(f"##### {brand}", anchors=False)
