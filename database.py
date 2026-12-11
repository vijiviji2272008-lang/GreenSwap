import streamlit as st
import mysql.connector
from mysql.connector import pooling
from config import DB_CONFIG, DB_SSL_CA, BASE_DIR

@st.cache_resource
def get_pool():
    cfg = dict(DB_CONFIG)
    if DB_SSL_CA:
        cfg.update(ssl_ca=DB_SSL_CA, ssl_verify_cert=True)
    return pooling.MySQLConnectionPool(pool_name="greenswap_pool", pool_size=5, **cfg)

def get_connection():
    return get_pool().get_connection()

def execute(sql, params=None, fetch=None, commit=True):
    conn = get_connection()
    cur = None
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        if fetch == "one":
            return cur.fetchone()
        if fetch == "all":
            return cur.fetchall()
        result = cur.lastrowid
        if commit:
            conn.commit()
        return result
    except Exception:
        if commit:
            conn.rollback()
        raise
    finally:
        if cur:
            cur.close()
        conn.close()

def initialize_database():
    # Database must already exist; run database.sql once before first launch.
    execute("SELECT 1", fetch="one")
