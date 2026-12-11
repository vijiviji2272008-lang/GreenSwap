import hashlib, hmac, secrets, re
import streamlit as st
from database import execute

_ITERATIONS = 310_000

def hash_password(password, salt=None):
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"

def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), _ITERATIONS).hex()
        return hmac.compare_digest(actual, digest_hex)
    except (ValueError, TypeError, AttributeError):
        return False

def register_user(name, email, password, phone=""):
    name, email, phone = (name or "").strip(), (email or "").strip().lower(), (phone or "").strip()
    if len(name) < 2:
        raise ValueError("Enter your name (at least 2 characters).")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter a valid email address.")
    if len(password or "") < 8:
        raise ValueError("Password must contain at least 8 characters.")
    try:
        return execute("INSERT INTO users (name,email,password_hash,phone) VALUES (%s,%s,%s,%s)",
                       (name, email, hash_password(password), phone))
    except Exception as exc:
        if getattr(exc, "errno", None) == 1062:
            raise ValueError("An account with this email already exists.") from exc
        raise

def login_user(email, password):
    user = execute("SELECT id,name,email,password_hash,role,status FROM users WHERE email=%s",
                   ((email or "").strip().lower(),), fetch="one")
    if not user or user["status"] != "active" or not verify_password(password or "", user["password_hash"]):
        return None
    st.session_state["user_id"] = user["id"]
    return user

def current_user():
    user_id = st.session_state.get("user_id")
    if not user_id:
        return None
    user = execute("SELECT id,name,email,phone,role,status,created_at FROM users WHERE id=%s",
                   (user_id,), fetch="one")
    if not user or user["status"] != "active":
        st.session_state.pop("user_id", None)
        return None
    return user

def logout_user():
    st.session_state.pop("user_id", None)
