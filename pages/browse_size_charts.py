# Browse Size Charts page: pick a brand and category to see its full size chart and fit reviews.

import streamlit as st
from common import (fit_badge, load_brands, load_categories, load_full_size_chart, show_top_bar)
from db_queries import get_fit_reviews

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

# Load dropdown options from database (cached in common.py)
brands = load_brands()
categories = load_categories()

brand_names = [row["brand_name"] for row in brands]
category_names = [row["category_name"] for row in categories]

# Filters
brand_col, category_col, unit_col = st.columns([2, 2, 1])

with brand_col:
    brand = st.selectbox("Brand", brand_names)

with category_col:
    category = st.selectbox("Category", category_names)

with unit_col:
    # required so clicking the selected unit again can't leave it empty
    unit = st.segmented_control("Units", options=["in", "cm"], default="in", required=True)

st.space("small")

# Find information about selected brand
selected_brand = next(
    row for row in brands
    if row["brand_name"] == brand
)

# Load the selected size chart from database
chart = load_full_size_chart(brand, category)

# Size chart on the left, fit reviews on the right (stacked on a phone)
chart_col, reviews_col = st.columns([3, 2], gap="large")

with chart_col:
    st.subheader(f"{brand} {category.lower()}", anchor=False)

    if selected_brand["fit_tendency"]:
        st.markdown(fit_badge(selected_brand["fit_tendency"]))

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
        st.dataframe(table_data, width="stretch", hide_index=True)
    else:
        st.info("No size chart is available for this brand and category.")

with reviews_col:
    st.subheader("Fit reviews", anchor=False)

    reviews = get_fit_reviews(brand_name=brand, category_name=category)

    if reviews:
        for review in reviews:
            with st.container(border=True):
                st.markdown(f"**Size {review['size_label']}** {fit_badge(review['fit_rating'])}")
                if review["review_text"]:
                    st.write(review["review_text"])
                reviewer = review["user_name"] or "Anonymous"
                st.caption(f"{reviewer} · {review['created_at']:%b %d, %Y}")
    else:
        st.caption("No fit reviews for this brand and category yet.")
