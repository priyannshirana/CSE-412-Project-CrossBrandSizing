# Login page: log in, create an account, or skip and continue as a guest.
# For now the user is only remembered in st.session_state.
# TODO: check and save accounts in the AppUser table once the database is connected.

import streamlit as st

st.set_page_config(page_title="Log in | CrossBrandSizing", page_icon="👕", layout="centered")

st.subheader("CrossBrandSizing")

with st.container(border=True):
    login_tab, signup_tab = st.tabs(["Log in", "Create account"])

    with login_tab:
        st.header("Welcome back")
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)

        if submitted:
            if email == "" or password == "":
                st.error("Please enter your email and password.")
            else:
                st.session_state["user_email"] = email
                st.switch_page("pages/2_Find_Your_Size.py")

    with signup_tab:
        st.header("Create your account")
        with st.form("signup_form"):
            name = st.text_input("Name")
            new_email = st.text_input("Email")
            new_password = st.text_input("Password", type="password")
            created = st.form_submit_button("Create account", type="primary", use_container_width=True)

        if created:
            if name == "" or new_email == "" or new_password == "":
                st.error("Please fill in every field.")
            else:
                st.session_state["user_name"] = name
                st.session_state["user_email"] = new_email
                st.switch_page("pages/2_Find_Your_Size.py")

    if st.button("Continue without an account", use_container_width=True):
        st.switch_page("pages/2_Find_Your_Size.py")
