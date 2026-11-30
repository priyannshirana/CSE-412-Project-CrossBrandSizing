# Landing page for NoGuess.

import streamlit as st

from common import BRANDS, is_logged_in, show_top_bar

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
    # TODO: switch_page to the Browse page once a teammate adds it
    if st.button("Browse size charts"):
        st.toast("The Browse page is coming soon.")

st.space("medium")

# Example chat so visitors can see what the app does.
# Streamlit boxes can't have a background color, so we use st.warning and
# make its colors white with dark text in .streamlit/config.toml (the yellow* settings).
# :gray-background[...] puts a tan highlight behind the question, like a chat bubble.
with st.container(horizontal=True, horizontal_alignment="center"):
    st.warning(
        ":gray-background[I'm a medium at UNIQLO. What should I get at Zara?]\n\n"
        "Get a **M**. It's within an inch of your UNIQLO M. "
        "Zara runs small, so go to a **L** if you want it relaxed.",
        width=760,
    )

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
    for brand in BRANDS:
        st.markdown(f"##### {brand}", anchors=False)
