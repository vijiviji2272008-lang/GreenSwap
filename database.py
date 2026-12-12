import os
import streamlit as st
from supabase import create_client, Client

SUPABASE_URL = st.secrets["https://yaycmojefrkqgvrqvlrh.supabase.co"]
SUPABASE_KEY = st.secrets["sb_publishable__d46C_RD1y3Dzlhc5c3U7Q_7b3I7WH6"]

@st.cache_resource
def get_supabase() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)

supabase = get_supabase()
