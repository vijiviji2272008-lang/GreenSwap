import hashlib
import hmac
import secrets
import re
import streamlit as st

from database import supabase

_ITERATIONS = 310_000


def hash_password(password, salt=None):
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    salt = salt or secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        _ITERATIONS
    )

    return f"{salt.hex()}${digest.hex()}"


def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)

        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            bytes.fromhex(salt_hex),
            _ITERATIONS
        ).hex()

        return hmac.compare_digest(actual, digest_hex)

    except (ValueError, TypeError, AttributeError):
        return False


def register_user(name, email, password, phone=""):

    name = (name or "").strip()
    email = (email or "").strip().lower()
    phone = (phone or "").strip()

    if len(name) < 2:
        raise ValueError("Enter your name.")

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter a valid email address.")

    if len(password or "") < 8:
        raise ValueError("Password must contain at least 8 characters.")

    existing = (
        supabase.table("users")
        .select("id")
        .eq("email", email)
        .limit(1)
        .execute()
    )

    if existing.data:
        raise ValueError("An account with this email already exists.")

    user_data = {
        "name": name,
        "email": email,
        "password_hash": hash_password(password),
        "phone": phone,
        "role": "user",
        "status": "active"
    }

    result = (
        supabase.table("users")
        .insert(user_data)
        .execute()
    )

    return result.data[0] if result.data else None


def login_user(email, password):

    email = (email or "").strip().lower()

    result = (
        supabase.table("users")
        .select("id,name,email,password_hash,role,status")
        .eq("email", email)
        .limit(1)
        .execute()
    )

    if not result.data:
        return None

    user = result.data[0]

    if user["status"] != "active":
        return None

    if not verify_password(password or "", user["password_hash"]):
        return None

    st.session_state["user_id"] = user["id"]

    return user


def current_user():

    user_id = st.session_state.get("user_id")

    if not user_id:
        return None

    result = (
        supabase.table("users")
        .select("id,name,email,phone,role,status,created_at")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )

    if not result.data:
        st.session_state.pop("user_id", None)
        return None

    user = result.data[0]

    if user["status"] != "active":
        st.session_state.pop("user_id", None)
        return None

    return user


def logout_user():
    st.session_state.pop("user_id", None)
