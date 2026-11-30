# Find Your Size page: the chat where users ask sizing questions.
# TODO: replace get_answer() with the Gemini agent that picks a tool and runs SQL.

import streamlit as st

st.set_page_config(page_title="Find your size | NoGuess", page_icon="👕", layout="centered")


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


# Top bar: app name on the left, page buttons on the right
# TODO: switch_page to Browse, Compare and History once a teammate adds them
logo, nav = st.columns([1, 2], vertical_alignment="center")
with logo:
    st.subheader("NoGuess", anchor=False)
with nav:
    with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
        st.markdown(":primary[**Ask**]")  # we are already on the Ask page
        if st.button("Browse", type="tertiary"):
            st.toast("The Browse page is coming soon.")
        if st.button("Compare", type="tertiary"):
            st.toast("The Compare page is coming soon.")
        if st.button("History", type="tertiary"):
            st.toast("The History page is coming soon.")

st.divider()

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

question = typed_question or clicked_question
if question:
    st.session_state["messages"].append({"role": "user", "content": question})
    answer = get_answer(question)
    st.session_state["messages"].append({"role": "assistant", "content": answer})
    st.rerun()
