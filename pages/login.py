# Login page: log in, create an account, or skip and continue as a guest.
# Accounts are checked and saved in the AppUser table (see auth.py).

import streamlit as st

from auth import log_in, sign_up
from common import show_top_bar

show_top_bar(current_page="Log in")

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
                user, error = log_in(email, password)
                if error:
                    st.error(error)
                else:
                    st.session_state["user"] = user
                    st.switch_page("pages/find_your_size.py")

        else:
            st.header("Create your account", anchor=False)
            with st.form("signup_form", border=False):
                name = st.text_input("Name")
                new_email = st.text_input("Email")
                new_password = st.text_input("Password", type="password")
                created = st.form_submit_button("Create account", type="primary", width="stretch")

            if created:
                user, error = sign_up(name, new_email, new_password)
                if error:
                    st.error(error)
                else:
                    st.session_state["user"] = user
                    st.switch_page("pages/find_your_size.py")

        with st.container(horizontal=True, horizontal_alignment="center"):
            if st.button("Continue without an account", type="tertiary"):
                # Guests can use the app, but their details aren't saved (no user_key)
                st.session_state["user"] = {
                    "user_key": None,
                    "name": "Guest",
                    "email": "",
                    "address": "",
                    "preferred_brands": [],
                }
                st.switch_page("pages/find_your_size.py")
