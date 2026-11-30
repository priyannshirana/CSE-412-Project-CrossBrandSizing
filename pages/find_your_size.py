# Find Your Size page: the chat where users ask sizing questions.
# TODO: replace get_answer() with the Gemini agent that picks a tool and runs SQL.

import streamlit as st


def get_answer(question):
    # Placeholder until the Gemini agent and database tools are connected
    return (
        "Thanks for asking! The sizing assistant isn't connected to the database yet, "
        f'so I can\'t answer "{question}" right now.'
    )


def show_message(role, content):
    # User messages sit in a bubble on the right, answers are plain text on the left
    if role == "user":
        with st.container(horizontal=True, horizontal_alignment="right"):
            with st.container(border=True, width="content"):
                st.write(content)
    else:
        st.write(content)
        st.space("small")


# Two columns: the chat on the left, brand info on the right.
# On a phone the columns stack, so the brand info moves below the chat.
chat_column, info_column = st.columns([2.2, 1], gap="large")

with chat_column:
    st.title("Find your size at any brand", anchor=False)
    st.markdown(":gray[Ask in plain words. Answers come from our size charts and fit reviews.]")

    if "user_email" in st.session_state:
        st.caption(f"Logged in as {st.session_state['user_email']}")

    st.space("small")

    # The chat history lives in session_state so it stays when the page reruns
    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    for message in st.session_state["messages"]:
        show_message(message["role"], message["content"])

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
        # Same brands and fit tendencies as data.sql
        # TODO: load these from the Brand table once the database is connected
        brand_fits = [
            ("H&M", "True to size"),
            ("Zara", "Runs small"),
            ("UNIQLO", "True to size"),
            ("Levi's", "True to size"),
            ("Gap", "True to size"),
            ("adidas", "True to size"),
        ]
        for brand, fit in brand_fits:
            # One row per brand: name on the left, fit on the right
            with st.container(horizontal=True, horizontal_alignment="distribute"):
                st.markdown(f"**{brand}**")
                if fit == "True to size":
                    st.markdown(f":gray[{fit}]")
                else:
                    # Highlight brands that don't fit true to size
                    st.markdown(f":primary[**{fit}**]")

question = typed_question or clicked_question
if question:
    st.session_state["messages"].append({"role": "user", "content": question})
    answer = get_answer(question)
    st.session_state["messages"].append({"role": "assistant", "content": answer})
    st.rerun()
