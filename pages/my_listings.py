import streamlit as st
from database import execute

def show(user):
    st.subheader("My listings")
    products = execute("SELECT * FROM listings WHERE owner_id=%s ORDER BY created_at DESC",(user["id"],),fetch="all")
    foods = execute("SELECT * FROM food_listings WHERE owner_id=%s ORDER BY created_at DESC",(user["id"],),fetch="all")
    st.markdown("#### Products")
    for item in products:
        with st.container(border=True):
            st.write(f"**{item['title']}** · {item['status']}")
            if item["status"] == "available" and st.button("Remove listing",key=f"delp_{item['id']}"):
                execute("UPDATE listings SET status='removed' WHERE id=%s AND owner_id=%s",(item["id"],user["id"]))
                st.rerun()
    st.markdown("#### Food offers")
    for item in foods:
        with st.container(border=True):
            st.write(f"**{item['title']}** · {item['status']}")
            if item["status"] == "available" and st.button("Remove offer",key=f"delf_{item['id']}"):
                execute("UPDATE food_listings SET status='removed' WHERE id=%s AND owner_id=%s",(item["id"],user["id"]))
                st.rerun()
