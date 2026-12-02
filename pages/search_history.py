# Search History page: get user's search history for easy review

import streamlit as st
from common import show_top_bar

show_top_bar(current_page="History")

st.title("Search history", anchor=False)
st.write("Your past questions and the size charts they used.")

# Temp sample data
# TODO: replace with real search result history using daatbase for logged in user
history_data = [
    {
        "When": "Nov 29, 6:42 PM",
        "Question": "I'm a medium at UNIQLO. What should I get at Zara in tops?",
        "Brand": "Zara",
        "Chart": "Tops, M",
    },
    {
        "When": "Nov 29, 6:40 PM",
        "Question": "Which brands run small in tops?",
        "Brand": "All brands",
        "Chart": "Tops",
    },
    {
        "When": "Nov 28, 4:15 PM",
        "Question": "Compare chest for size M",
        "Brand": "All brands",
        "Chart": "Tops, M",
    },
    {
        "When": "Nov 28, 4:10 PM",
        "Question": "Show H&M bottoms",
        "Brand": "H&M",
        "Chart": "Bottoms",
    },
    {
        "When": "Nov 27, 9:02 PM",
        "Question": "What size is a 32 waist at Levi's?",
        "Brand": "Levi's",
        "Chart": "Bottoms, 32",
    },
]

st.dataframe(
    history_data,
    use_container_width = True,
    hide_index = True,
)

# TODO: remove once real data is added from db
st.caption("Sample rows for the mockup.")