# Landing page for CrossBrandSizing.
# Run the app with:  streamlit run app.py

import streamlit as st

st.set_page_config(page_title="CrossBrandSizing", page_icon="👕", layout="centered")

# Top bar: app name on the left, log in button on the right
left, right = st.columns([3, 1])
with left:
    st.subheader("CrossBrandSizing")
with right:
    if st.button("Log in", use_container_width=True):
        st.switch_page("pages/1_Login.py")

# Hero section
st.title("Know your size at every brand.")
st.write(
    "Being a medium at one store and a large at another is annoying. "
    "Ask once and get the size that fits."
)

if st.button("Get started", type="primary"):
    st.switch_page("pages/2_Find_Your_Size.py")

# Example chat so visitors can see what the app does
with st.container(border=True):
    with st.chat_message("user"):
        st.write("I'm a medium at UNIQLO. What should I get at Zara?")
    with st.chat_message("assistant"):
        st.write(
            "Get a **M**. It's within an inch of your UNIQLO M. "
            "Zara runs small, so go to a **L** if you want it relaxed."
        )

st.divider()

# How it works: three short steps side by side
st.header("How it works")
step1, step2, step3 = st.columns(3)
with step1:
    st.caption("1")
    st.markdown("**Ask**")
    st.write('Type a question like "I\'m a M at UNIQLO, what should I get at Zara?"')
with step2:
    st.caption("2")
    st.markdown("**We check the charts**")
    st.write("The assistant looks up size charts and fit reviews for each brand.")
with step3:
    st.caption("3")
    st.markdown("**Pick your size**")
    st.write("Get a size, the measurements behind it, and how the brand fits.")

st.divider()

# Brands we have size charts for (same brands as data.sql)
st.caption("Size charts for")
brands = ["H&M", "Zara", "UNIQLO", "Levi's", "Gap", "adidas"]
brand_columns = st.columns(len(brands))
for column, brand in zip(brand_columns, brands):
    column.markdown(f"**{brand}**")
