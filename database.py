import streamlit as st
from supabase import create_client, Client


@st.cache_resource
def get_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


supabase = get_supabase()


def initialize_database():
    """Supabase tables are managed through the Supabase dashboard."""
    return True


def execute(query, params=None, fetch=None):
    """Legacy SQL compatibility is not available with Supabase client."""
    raise NotImplementedError(
        "This function uses SQL syntax and must be converted to Supabase queries."
    )
