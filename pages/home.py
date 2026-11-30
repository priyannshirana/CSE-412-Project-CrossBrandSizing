# Landing page for NoGuess.

import streamlit as st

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
        st.switch_page("pages/find_your_size.py")
    # TODO: switch_page to the Browse page once a teammate adds it
    if st.button("Browse size charts"):
        st.toast("The Browse page is coming soon.")

st.space("medium")

# Example chat so visitors can see what the app does
with st.container(horizontal=True, horizontal_alignment="center"):
    with st.container(border=True, width=760):
        with st.container(horizontal=True, horizontal_alignment="right"):
            with st.container(border=True, width="content"):
                st.write("I'm a medium at UNIQLO. What should I get at Zara?")
        st.write(
            "Get a **M**. It's within an inch of your UNIQLO M. "
            "Zara runs small, so go to a **L** if you want it relaxed."
        )

st.space("large")

# How it works: three short steps side by side
st.header("How it works", anchor=False)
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

# Brands we have size charts for (same brands as data.sql)
st.caption("Size charts for")
brands = ["H&M", "Zara", "UNIQLO", "Levi's", "Gap", "adidas"]
with st.container(horizontal=True, horizontal_alignment="distribute"):
    for brand in brands:
        st.markdown(f"##### {brand}", anchors=False)
