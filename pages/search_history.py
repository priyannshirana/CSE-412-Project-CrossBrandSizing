# Search History page: get user's search history for easy review

import streamlit as st
from common import is_logged_in, show_top_bar
from db_queries import get_search_history

if not is_logged_in():
    st.switch_page("pages/login.py")

show_top_bar(current_page="History")

st.title("Search history", anchor=False)
st.write("Your past questions and the size charts they used.")

user = st.session_state["user"]

# Guests have no user_key, so their searches aren't saved
if user["user_key"] is None:
    st.info("You're using NoGuess as a guest. Create an account to save your search history.")
    if st.button("Create an account", type = "primary"):
        del st.session_state["user"]
        st.switch_page("pages/login.py")
    st.stop()

# Load the logged-in user's searches from database
history_data = []

for row in get_search_history(user_key = user["user_key"], limit = 50):
    # Brands looked up, e.g. "UNIQLO → Zara" for a size conversion
    brands = [name for name in (row["source_brand"], row["target_brand"]) if name]
    chart = ", ".join(part for part in (row["category_name"], row["size_label"]) if part)

    # Hour without a leading zero (works on Windows and Mac)
    searched_at = row["searched_at"]
    hour = searched_at.hour % 12 or 12

    history_data.append(
        {
            "When": f"{searched_at:%b %d}, {hour}:{searched_at:%M %p}",
            "Question": row["query_text"],
            "Brand": " → ".join(brands) or "All brands",
            "Chart": chart or "---",
            "Result": row["result_summary"] or "---",
        }
    )

if history_data:
    st.dataframe(
        history_data,
        width = "stretch",
        hide_index = True,
    )
else:
    st.caption("No searches yet. Ask a question on the Ask page and it will show up here.")
