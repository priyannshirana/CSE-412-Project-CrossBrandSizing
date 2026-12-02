# Compare Brands page: see how measurements change across brands.

import streamlit as st
from common import show_top_bar

show_top_bar(current_page="Compare")

st.title("Compare brands", anchor=False)
st.write("See how one measurement for the same size across every brand.")

# Filters
measurement_col, size_col, unit_col = st.columns(3)

with measurement_col:
    measurement = st.selectbox(
        "Measurement",
        ["Chest", "Waist", "Hips"],
    )

with size_col:
    size = st.selectbox(
        "Size", 
        ["XS", "S", "M", "L", "XL", "XXL"],
        index = 2, 
    )

with unit_col:
    user_measurement = st.text_input(
        f"Your {measurement.lower()} (optional)",
        placeholder = "38 in",
    )

st.space("small")

# Temp sample data
# TODO: load the comparison data from the database once the tools are connected
comparison_data = [
    {"Brand": "H&M", "Measurement": "38 in"},
    {"Brand": "Zara", "Measurement": "39 in"},
    {"Brand": "UNIQLO", "Measurement": "38.5 in"},
    {"Brand": "Levi's", "Measurement": "40 in"},
    {"Brand": "Gap", "Measurement": "39.5 in"},
    {"Brand": "adidas", "Measurement": "40.5 in"},
]

with st.container(border=True):
    st.subheader(f"{measurement}, size {size}", anchor=False)

    st.dataframe(
        comparison_data,
        use_container_width = True,
        hide_index = True,
    )

    # TODO: remove once real values are added from db
    st.caption("Sample values for mockup.")