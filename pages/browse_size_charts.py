# Browse Size Charts page: pick a brand and category to see its full size chart and fit reviews.

import streamlit as st
from common import show_top_bar
from db_queries import (list_brands, list_categories, get_full_size_chart, get_fit_reviews)

def convert_unit(value, unit):
    """Convert an in to cm."""
    if value is None:
        return None

    if unit == "cm":
        return round(value * 2.54, 1)

    return round(value, 1)

def format_range(min_value, max_value, unit):
    """Format a measurement range for the size chart."""
    if min_value is None or max_value is None:
        return "---"

    minimum = convert_unit(min_value, unit)
    maximum = convert_unit(max_value, unit)

    if minimum == maximum:
        return f"{minimum:g} {unit}"

    return f"{minimum:g}-{maximum:g} {unit}"

show_top_bar(current_page="Browse")

st.title("Browse size charts", anchor=False)
st.write("Pick a brand and category to see its full size chart.")

# Load dropdown options from database
brands = list_brands()
categories = list_categories()

brand_names = [row["brand_name"] for row in brands]
category_names = [row["category_name"] for row in categories]

# Filters
brand_col, category_col, unit_col = st.columns([2, 2, 1])

with brand_col:
    brand = st.selectbox("Brand", brand_names)

with category_col:
    category = st.selectbox("Category", category_names)

with unit_col:
    unit = st.radio("Unit", ["in", "cm"], horizontal = True, label_visibility = "collapsed")

st.space("small")

# Find information about selected brand
selected_brand = next(
    row for rows in brands
    if row["brand_name"] == brand
)

# Load the selected size chart from database
chart = get_full_size_chart(brand_name=brand, category_name=category)

st.subheader(f"{brand} {category.lower()}", anchor=False)

if selected_brand["fit_tendency"]:
    st.caption(selected_brand["fit_tendency"])

# Build the table for display
table_data = []

for row in chart:
    if category == "Tops":
        table_data.append(
            {"Size": row["size_label"], 
            "Chest": format_range(row["chest_min"], row["chest_max"], unit), 
            "Waist": format_range(row["waist_min"], row["waist_max"], unit)}
        )
    else:
        table_data.append(
            {"Size": row["size_label"],
             "Waist": format_range(row["waist_min"], row["waist_max"], unit)}
        )

if table_data:
    st.dataframe(table_data, use_container_width=True, hide_index=True)
else:
    st.info("No size chart is available for this brand and category.")

st.subheader("Fit reviews", anchor=False)

# TODO: connect the FitReview table to get data
st.caption("Fit reviews will be here once we have them.")

"""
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
"""