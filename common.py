# Things every page uses: the brand list, cached database lookups, fit badges and the top bar.

import streamlit as st

from db_queries import get_full_size_chart, get_size_charts, list_brands, list_categories

# Pages in the top bar, in order: (label, file)
APP_PAGES = [
    ("Home", "pages/home.py"),
    ("Ask", "pages/find_your_size.py"),
    ("Browse", "pages/browse_size_charts.py"),
    ("Compare", "pages/compare_brands.py"),
    ("History", "pages/search_history.py"),
]


# Brands, categories and size charts rarely change, so keep them for 10 minutes
# instead of asking the database again every time the page reruns.
@st.cache_data(ttl=600, show_spinner=False)
def load_brands():
    return list_brands()


@st.cache_data(ttl=600, show_spinner=False)
def load_categories():
    return list_categories()


@st.cache_data(ttl=600, show_spinner=False)
def load_size_labels(category_name):
    # Every size label used in this category, in size chart order
    size_labels = []
    for row in get_size_charts(category_name=category_name, gender_or_fit="Men"):
        if row["size_label"] not in size_labels:
            size_labels.append(row["size_label"])
    return size_labels


@st.cache_data(ttl=600, show_spinner=False)
def load_full_size_chart(brand_name, category_name):
    return get_full_size_chart(brand_name=brand_name, category_name=category_name)


def get_brand_fits():
    # Brands and how they fit, from the Brand table
    return [(row["brand_name"], row["fit_tendency"] or "True to size") for row in load_brands()]


def get_brands():
    return [brand for brand, fit in get_brand_fits()]


def fit_badge(fit):
    # Teal badge when a brand or size fits as expected, ochre when it doesn't
    if fit in ("True to size", "Fits you"):
        return f":green-badge[{fit}]"
    return f":orange-badge[{fit}]"


def is_logged_in():
    return "user" in st.session_state


def show_top_bar(current_page=""):
    # NoGuess on the left, links on the right.
    # Logged out: How it works, Log in. Logged in: the app pages and a profile menu.
    logo, links = st.columns([1, 3], vertical_alignment="center")
    with logo:
        st.subheader(":primary[NoGuess]", anchor=False)

    with links:
        with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
            if is_logged_in():
                show_app_links(current_page)
                show_profile_menu()
            else:
                if current_page == "Home":
                    # A link starting with # scrolls to that section of the same page
                    st.markdown("[How it works](#how-it-works)")
                else:
                    st.page_link("pages/home.py", label="How it works")
                if current_page != "Log in" and st.button("Log in", type="primary"):
                    st.switch_page("pages/login.py")

    st.divider()


def show_app_links(current_page):
    # page_link goes straight to the page, so the current page doesn't rerun first
    for page_name, page_file in APP_PAGES:
        if page_name == current_page:
            # The page we are on is shown in the accent color (not bold, so the links don't shift)
            st.page_link(page_file, label=f":primary[{page_name}]")
        else:
            st.page_link(page_file, label=page_name)


def show_profile_menu():
    user = st.session_state["user"]
    with st.popover("", icon=":material/account_circle:", type="tertiary"):
        st.markdown(f"**{user['name']}**")
        if user["email"]:
            st.caption(user["email"])
        st.page_link("pages/profile.py", label="My profile", icon=":material/person:")
        if st.button("Log out", icon=":material/logout:", type="tertiary"):
            del st.session_state["user"]
            st.switch_page("pages/home.py")
