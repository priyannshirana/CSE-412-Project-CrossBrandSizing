# Compare Brands page: see how measurements change across brands.

import streamlit as st
from common import show_top_bar
from db_queries import list_categories, get_size_charts, compare_measurements_across_brands

def format_range(min_value, max_value):
    """Format a measurement range in inches."""
    if min_value is None or max_value is None:
        return "---"

    if min_value == max_value:
        return f"{min_value:g} in"

    return f"{min_value:g}-{max_value:g} in"

def fit_for_user(min_value, max_value, user_value):
    """Say how a brand's range compares to the user's own measurement."""
    if min_value is None or max_value is None:
        return "---"

    if user_value < min_value:
        return "Too big"

    if user_value > max_value:
        return "Too small"

    return "Fits you"

show_top_bar(current_page="Compare")

st.title("Compare brands", anchor=False)
st.write("See how one measurement for the same size changes across every brand.")

# Filters
category_col, measurement_col, size_col, user_col = st.columns(4)

with category_col:
    category = st.selectbox(
        "Category",
        [row["category_name"] for row in list_categories()],
    )

with measurement_col:
    # Bottoms only have waist measurements in the database
    if category == "Tops":
        measurement_options = ["Chest", "Waist"]
    else:
        measurement_options = ["Waist"]

    measurement = st.selectbox(
        "Measurement",
        measurement_options,
    )

with size_col:
    # Every size label used in this category, in size chart order
    size_options = []
    for row in get_size_charts(category_name = category, gender_or_fit = "Men"):
        if row["size_label"] not in size_options:
            size_options.append(row["size_label"])

    size = st.selectbox(
        "Size",
        size_options,
        index = size_options.index("M") if "M" in size_options else 0,
    )

with user_col:
    user_measurement = st.number_input(
        f"Your {measurement.lower()} in inches (optional)",
        min_value = 0.0,
        value = None,
        step = 0.5,
        placeholder = "38",
    )

st.space("small")

# Load the comparison data from database
rows = compare_measurements_across_brands(size_label = size, category_name = category)

key = measurement.lower()
comparison_data = []

for row in rows:
    min_value = row[f"{key}_min"]
    max_value = row[f"{key}_max"]

    table_row = {"Brand": row["brand_name"], measurement: format_range(min_value, max_value)}

    if user_measurement is not None:
        table_row["For you"] = fit_for_user(min_value, max_value, user_measurement)

    comparison_data.append(table_row)

with st.container(border=True):
    st.subheader(f"{measurement}, size {size}", anchor=False)

    if comparison_data:
        st.dataframe(
            comparison_data,
            width = "stretch",
            hide_index = True,
        )
    else:
        st.info(f"No brand has a size {size} in {category.lower()}.")
