from pathlib import Path
from uuid import uuid4
from io import BytesIO

from PIL import Image, UnidentifiedImageError
import streamlit as st

from config import UPLOAD_DIR
from database import supabase


CATEGORIES = [
    "Clothing",
    "Books",
    "Electronics",
    "Home & Kitchen",
    "Furniture",
    "Toys",
    "Other"
]

ALLOWED_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp"
}

MAX_IMAGE_SIZE = 5 * 1024 * 1024


# --------------------------------
# SAVE PRODUCT IMAGE
# --------------------------------

def save_image(uploaded_file):

    if not uploaded_file:
        return None

    data = uploaded_file.getvalue()

    if len(data) > MAX_IMAGE_SIZE:
        raise ValueError("Image must be 5 MB or smaller.")

    try:
        image = Image.open(BytesIO(data))
        fmt = image.format
        image.verify()

    except (UnidentifiedImageError, OSError):
        raise ValueError("Upload a valid JPG, PNG or WEBP image.")

    if fmt not in ALLOWED_FORMATS:
        raise ValueError("Only JPG, PNG and WEBP images are supported.")

    filename = f"{uuid4().hex}{ALLOWED_FORMATS[fmt]}"

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    (UPLOAD_DIR / filename).write_bytes(data)

    return f"assets/uploads/{filename}"


# --------------------------------
# NOTIFICATIONS
# --------------------------------

def notify(user_id, title, message):

    response = supabase.table("notifications").insert({
        "user_id": user_id,
        "title": title[:150],
        "message": message[:1000]
    }).execute()

    return response.data


# --------------------------------
# ENVIRONMENTAL IMPACT
# --------------------------------

def log_impact(user_id, event_type, item_type, item_id, notes=""):

    response = supabase.table("impact_events").insert({
        "user_id": user_id,
        "event_type": event_type,
        "item_type": item_type,
        "item_id": item_id,
        "notes": notes
    }).execute()

    return response.data


# --------------------------------
# PAGE HEADER
# --------------------------------

def render_header(title, subtitle=""):

    st.title(title)

    if subtitle:
        st.caption(subtitle)


# --------------------------------
# DISPLAY PRODUCT IMAGE
# --------------------------------

def image_display(path):

    if path:

        p = Path(path)

        if not p.is_absolute():
            p = Path(__file__).resolve().parents[1] / p

        if p.exists():
            st.image(str(p), use_container_width=True)

        else:
            st.caption("Product image unavailable.")

    else:
        st.caption("No image uploaded.")
