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


# Top bar: app name on the left, page buttons on the right
# TODO: switch_page to Browse, Compare and History once a teammate adds them
logo, ask_button, browse_button, compare_button, history_button = st.columns([3, 1, 1.2, 1.3, 1.2])
with logo:
    st.subheader("NoGuess")
with ask_button:
    st.button("Ask", type="tertiary", disabled=True)  # we are already on the Ask page
with browse_button:
    if st.button("Browse", type="tertiary"):
        st.toast("The Browse page is coming soon.")
with compare_button:
    if st.button("Compare", type="tertiary"):
        st.toast("The Compare page is coming soon.")
with history_button:
    if st.button("History", type="tertiary"):
        st.toast("The History page is coming soon.")

st.title("Find your size at any brand")
st.write("Ask in plain words. Answers come from our size charts and fit reviews.")

if "user_email" in st.session_state:
    st.caption(f"Logged in as {st.session_state['user_email']}")

# The chat history lives in session_state so it stays when the page reruns
if "messages" not in st.session_state:
    st.session_state["messages"] = []

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Example questions the user can click instead of typing
st.caption("Try one of these")
suggestions = [
    "Which brands run small in tops?",
    "Compare chest for size M",
    "Show H&M bottoms",
]
clicked_question = None
suggestion_columns = st.columns(len(suggestions))
for column, suggestion in zip(suggestion_columns, suggestions):
    if column.button(suggestion, use_container_width=True):
        clicked_question = suggestion

typed_question = st.chat_input("Ask about a brand or size")

question = typed_question or clicked_question
if question:
    st.session_state["messages"].append({"role": "user", "content": question})
    answer = get_answer(question)
    st.session_state["messages"].append({"role": "assistant", "content": answer})
    st.rerun()
