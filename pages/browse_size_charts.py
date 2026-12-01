# Browse Size Charts page: pick a brand and category to see its full size chart and fit reviews.

import streamlit as st
from common import BRANDS, show_top_bar

show_top_bar(current_page="Browse")

st.title("Browse size charts", anchor=False)
st.write("Pick a brand and category to see its full size chart.")

# Filters
brand_col, category_col, unit_col = st.columns([2, 2, 1])

with brand_col:
    brand = st.selectbox("Brand", BRANDS)

with category_col:
    category = st.selectbox("Category", ["Tops", "Bottoms"])

with unit_col:
    unit = st.radio(
        "Unit",
        ["in", "cm"],
        horizontal = True,
        label_visibility = "collapsed",
    )

st.space("small")

# Temp sample data
# TODO: load the size chart and fit reviews from the database once the tools are connected
st.subheader(f"{brand} {category.lower()}", anchor=False)

if brand == "Zara":
    st.caption("Runs small")

sample_chart = [
    {"Size": "XS", "Chest": "34 in", "Waist": "28 in", "Hips": "34 in"},
    {"Size": "S", "Chest": "36 in", "Waist": "30 in", "Hips": "36 in"},
    {"Size": "M", "Chest": "39 in", "Waist": "33 in", "Hips": "39 in"},
    {"Size": "L", "Chest": "41 in", "Waist": "35 in", "Hips": "41 in"},
    {"Size": "XL", "Chest": "44 in", "Waist": "38 in", "Hips": "44 in"},
    {"Size": "XXL", "Chest": "47 in", "Waist": "41 in", "Hips": "47 in"},
]

st.dataframe(
    sample_chart, 
    use_container_width = True,
    hide_index = True,
)

st.subheader("Fit reviews", anchor=False)

with st.container(border=True):
    st.write("Runs small, I sized up one. [sample review]")

with st.container(border=True):
    st.write("Shoulders are narrow compared to UNIQLO. [sample review]")
    