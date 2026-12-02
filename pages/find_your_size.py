# Find Your Size page: the chat where users ask sizing questions.
# The Gemini agent (agent.py) picks a tool, runs SQL, and writes the answer.

import streamlit as st

from agent import ask
from common import fit_badge, get_brand_fits, is_logged_in, show_top_bar

# Only logged-in users (or guests who chose to continue) can use the chat
if not is_logged_in():
    st.switch_page("pages/login.py")


def show_message(role, content, rows=None):
    # Same chat look as the example on the landing page:
    # the user's messages on the right, NoGuess answers on the left
    if role == "user":
        # width="content" makes the bubble only as wide as the text,
        # so the right-aligned container can push it to the right edge
        with st.container(horizontal_alignment="right"):
            with st.chat_message(role, avatar=":material/person:", width="content"):
                st.write(content)
        return

    with st.chat_message(role, avatar=":material/checkroom:"):
        st.write(content)
        # The size chart rows the answer came from, with readable column names
        # (fit_tendency becomes "Fit tendency")
        if rows:
            readable_rows = [
                {key.replace("_", " ").capitalize(): value for key, value in row.items()}
                for row in rows
            ]
            st.dataframe(readable_rows, width="stretch", hide_index=True)


show_top_bar(current_page="Ask")

# Two columns: the chat on the left, brand info on the right.
# On a phone the columns stack, so the brand info moves below the chat.
chat_column, info_column = st.columns([2.2, 1], gap="large")

with chat_column:
    st.title("Find your size at any brand", anchor=False)
    st.markdown(":gray[Ask in plain words. Answers come from our size charts and fit reviews.]")

    st.space("small")

    # The chat history lives in session_state so it stays when the page reruns
    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    # The conversation goes in its own container so a new question can be added to it later
    thread = st.container()
    with thread:
        for message in st.session_state["messages"]:
            show_message(message["role"], message["content"], message.get("rows"))

    # Example questions the user can click instead of typing
    suggestions = [
        "Which brands run small in tops?",
        "Compare chest for size M",
        "Show H&M bottoms",
    ]
    clicked_question = None
    if len(st.session_state["messages"]) == 0:
        st.caption("Try one of these")
    with st.container(horizontal=True):
        for suggestion in suggestions:
            if st.button(suggestion):
                clicked_question = suggestion

    typed_question = st.chat_input("Ask about a brand or size")

with info_column:
    with st.container(border=True):
        st.markdown("#### Brands we cover", anchors=False)
        st.caption("How each brand fits, from our fit reviews")
        # Show the user's preferred brands first, marked with a star
        preferred = st.session_state["user"]["preferred_brands"]
        brand_fits = get_brand_fits()
        my_brands = [(brand, fit) for brand, fit in brand_fits if brand in preferred]
        other_brands = [(brand, fit) for brand, fit in brand_fits if brand not in preferred]
        sorted_brands = my_brands + other_brands
        for brand, fit in sorted_brands:
            # One row per brand: name on the left, fit badge on the right
            with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
                if brand in preferred:
                    st.markdown(f"**{brand}** :primary[:material/star:]")
                else:
                    st.markdown(f"**{brand}**")
                st.markdown(fit_badge(fit))

question = typed_question or clicked_question

# A question typed on the landing page before logging in
if "pending_question" in st.session_state:
    question = st.session_state.pop("pending_question")

if question:
    # Earlier messages give the agent context for follow-up questions
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state["messages"]]
    st.session_state["messages"].append({"role": "user", "content": question})

    # Show the question right away, with a spinner where the answer will go
    with thread:
        show_message("user", question)
        with st.chat_message("assistant", avatar=":material/checkroom:"):
            with st.spinner("Checking the size charts..."):
                result = ask(question, user_key=st.session_state["user"]["user_key"], history=history)
    st.session_state["messages"].append(
        {"role": "assistant", "content": result["answer"], "rows": result["rows"]}
    )
    st.rerun()
