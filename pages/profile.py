# Profile page: personal details and preferred brands.
# Name, email and address are saved in the AppUser table.
# Preferred brands have no column in the database yet, so they are only kept in st.session_state.

import streamlit as st

from auth import update_profile
from common import get_brands, is_logged_in, show_top_bar

if not is_logged_in():
    st.switch_page("pages/login.py")

show_top_bar(current_page="Profile")

user = st.session_state["user"]

with st.container(horizontal=True, horizontal_alignment="center"):
    with st.container(width=640):
        st.title("Your profile", anchor=False)

        if user["user_key"] is None:
            # Guests have no account, so there is nothing to save yet
            st.info("You're using NoGuess as a guest. Create an account to save your details.")
            if st.button("Create an account", type="primary"):
                del st.session_state["user"]
                st.switch_page("pages/login.py")
        else:
            st.markdown(":gray[Your details and the brands you shop at most.]")

            with st.form("profile_form"):
                st.markdown("#### Personal details", anchors=False)
                name = st.text_input("Name", value=user["name"])
                email = st.text_input("Email", value=user["email"])
                address = st.text_input("Address", value=user["address"])

                st.space("small")
                st.markdown("#### Preferred brands", anchors=False)
                st.caption("We'll show these brands first when you ask about sizes.")
                preferred_brands = st.multiselect(
                    "Preferred brands",
                    get_brands(),
                    default=user["preferred_brands"],
                    label_visibility="collapsed",
                    placeholder="Choose brands",
                )

                saved = st.form_submit_button("Save changes", type="primary")

            if saved:
                updated_user, error = update_profile(user["user_key"], name, email, address)
                if error:
                    st.error(error)
                else:
                    updated_user["preferred_brands"] = preferred_brands
                    st.session_state["user"] = updated_user
                    st.success("Your profile is saved.")
