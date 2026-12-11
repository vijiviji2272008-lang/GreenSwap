import streamlit as st
from authentication import current_user, login_user, register_user, logout_user
from database import initialize_database, execute
from config import APP_NAME
from utils.helpers import render_header

st.set_page_config(page_title=APP_NAME, page_icon="♻️", layout="wide")
initialize_database()

def login_view():
    st.title("♻️ GreenSwap")
    st.caption("Give useful things a second life.")
    tab1, tab2 = st.tabs(["Login", "Create account"])
    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email").strip().lower()
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
        if submitted:
            user = login_user(email, password)
            if user:
                st.success("Welcome back!")
                st.rerun()
            st.error("Invalid email/password or inactive account.")
    with tab2:
        with st.form("register_form"):
            name = st.text_input("Full name")
            email = st.text_input("Email address")
            phone = st.text_input("Phone (optional)")
            password = st.text_input("Password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account", use_container_width=True)
        if submitted:
            try:
                if password != confirm:
                    raise ValueError("Passwords do not match.")
                register_user(name, email, password, phone)
                st.success("Account created. Please log in.")
            except ValueError as exc:
                st.error(str(exc))

user = current_user()
if not user:
    login_view()
    st.stop()

with st.sidebar:
    st.title("♻️ GreenSwap")
    st.write(f"Signed in as **{user['name']}**")
    page = st.radio("Navigate", ["Dashboard", "Marketplace", "Food donations", "My requests", "My listings", "Impact", "Admin"] if user["role"] == "admin" else ["Dashboard", "Marketplace", "Food donations", "My requests", "My listings", "Impact"])
    if st.button("Log out", use_container_width=True):
        logout_user()
        st.rerun()

render_header(page, "Reuse • Share • Reduce waste")
if page == "Dashboard":
    c1, c2, c3 = st.columns(3)
    c1.metric("Available products", execute("SELECT COUNT(*) n FROM listings WHERE status='available'", fetch="one")["n"])
    c2.metric("Available food posts", execute("SELECT COUNT(*) n FROM food_listings WHERE status='available'", fetch="one")["n"])
    c3.metric("Your requests", execute("SELECT COUNT(*) n FROM requests WHERE requester_id=%s", (user["id"],), fetch="one")["n"])
    st.info("Browse the marketplace, share surplus food, or list items you no longer need.")
elif page == "Marketplace":
    from pages.marketplace import show
    show(user)
elif page == "Food donations":
    from pages.food_donation import show
    show(user)
elif page == "My requests":
    from pages.requests_page import show
    show(user)
elif page == "My listings":
    from pages.my_listings import show
    show(user)
elif page == "Impact":
    from pages.impact import show
    show(user)
elif page == "Admin":
    from pages.admin import show
    show(user)
