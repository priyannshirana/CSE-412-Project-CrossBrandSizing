# Things every page uses: the brand list and the top bar.

import streamlit as st

# Brands and how they fit (same as the Brand table in data.sql)
# TODO: load these from the Brand table once the database is connected
BRAND_FITS = [
    ("H&M", "True to size"),
    ("Zara", "Runs small"),
    ("UNIQLO", "True to size"),
    ("Levi's", "True to size"),
    ("Gap", "True to size"),
    ("adidas", "True to size"),
]
BRANDS = [brand for brand, fit in BRAND_FITS]


def is_logged_in():
    return "user" in st.session_state


def show_top_bar(current_page=""):
    # NoGuess on the left, links on the right.
    # Logged out: How it works, Log in. Logged in: the app pages and a profile menu.
    logo, links = st.columns([1, 3], vertical_alignment="center")
    with logo:
        st.subheader(":blue[NoGuess]", anchor=False)

    with links:
        with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
            if is_logged_in():
                show_app_links(current_page)
                show_profile_menu()
            else:
                if current_page == "Home":
                    # A link starting with # scrolls to that section of the same page
                    st.markdown("[How it works](#how-it-works)")
                elif st.button("How it works", type="tertiary"):
                    # From other pages, go back to the landing page
                    st.switch_page("pages/home.py")
                if current_page != "Log in" and st.button("Log in", type="primary"):
                    st.switch_page("pages/login.py")

    st.divider()


def show_app_links(current_page):
    # TODO: switch_page to Browse, Compare and History once a teammate adds them
    for page_name in ["Ask", "Browse", "Compare", "History"]:
        if page_name == current_page:
            # The page we are on is shown in the accent color instead of as a button
            st.markdown(f":primary[**{page_name}**]")
        elif st.button(page_name, type="tertiary"):
            if page_name == "Ask":
                st.switch_page("pages/find_your_size.py")
            elif page_name == "Browse":
                st.switch_page("pages/browse_size_charts.py")
            elif page_name == "Compare":
                st.switch_page("pages/compare_brands.py")
            elif page_name == "History":
                            st.switch_page("pages/search_history.py")


def show_profile_menu():
    user = st.session_state["user"]
    with st.popover("", icon=":material/account_circle:", type="tertiary"):
        st.markdown(f"**{user['name']}**")
        if user["email"]:
            st.caption(user["email"])
        if st.button("My profile", icon=":material/person:", type="tertiary"):
            st.switch_page("pages/profile.py")
        if st.button("Log out", icon=":material/logout:", type="tertiary"):
            del st.session_state["user"]
            st.switch_page("pages/home.py")
