import streamlit as st

def init_session():
    """Initializes default session state variables."""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user_info' not in st.session_state:
        st.session_state.user_info = None

def login_user(user_data):
    st.session_state.logged_in = True
    st.session_state.user_info = user_data
    st.rerun()

def logout_user():
    st.session_state.logged_in = False
    st.session_state.user_info = None
    st.rerun()
