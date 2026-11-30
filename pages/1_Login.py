# Login page: log in, create an account, or skip and continue as a guest.
# For now the user is only remembered in st.session_state.
# TODO: check and save accounts in the AppUser table once the database is connected.

import streamlit as st

st.set_page_config(page_title="Log in | NoGuess", page_icon="👕", layout="centered")

st.subheader("NoGuess", anchor=False)

st.space("large")

# The login card, centered on the page
with st.container(horizontal=True, horizontal_alignment="center"):
    with st.container(border=True, width=460):
        mode = st.segmented_control(
            "Mode",
            ["Log in", "Create account"],
            default="Log in",
            required=True,
            label_visibility="collapsed",
            width="stretch",
        )

        if mode == "Log in":
            st.header("Welcome back", anchor=False)
            with st.form("login_form", border=False):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log in", type="primary", width="stretch")

            if submitted:
                if email == "" or password == "":
                    st.error("Please enter your email and password.")
                else:
                    st.session_state["user_email"] = email
                    st.switch_page("pages/2_Find_Your_Size.py")

        else:
            st.header("Create your account", anchor=False)
            with st.form("signup_form", border=False):
                name = st.text_input("Name")
                new_email = st.text_input("Email")
                new_password = st.text_input("Password", type="password")
                created = st.form_submit_button("Create account", type="primary", width="stretch")

            if created:
                if name == "" or new_email == "" or new_password == "":
                    st.error("Please fill in every field.")
                else:
                    st.session_state["user_name"] = name
                    st.session_state["user_email"] = new_email
                    st.switch_page("pages/2_Find_Your_Size.py")

        with st.container(horizontal=True, horizontal_alignment="center"):
            if st.button("Continue without an account", type="tertiary"):
                st.switch_page("pages/2_Find_Your_Size.py")
