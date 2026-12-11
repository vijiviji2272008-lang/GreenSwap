import streamlit as st
from database import execute
from utils.helpers import notify

def show(user):
    st.subheader("Surplus food sharing")
    with st.expander("＋ Share surplus food"):
        with st.form("food_form", clear_on_submit=True):
            title = st.text_input("Food name")
            description = st.text_area("Description, ingredients and allergens")
            quantity = st.text_input("Quantity")
            pickup = st.text_input("Pickup location")
            expiry = st.date_input("Best before / available until")
            submit = st.form_submit_button("Publish food offer")
        if submit:
            if len(title.strip()) < 2 or not quantity.strip() or not pickup.strip():
                st.error("Food name, quantity and pickup location are required.")
            else:
                execute("""INSERT INTO food_listings
                (owner_id,title,description,quantity,pickup_location,available_until)
                VALUES (%s,%s,%s,%s,%s,%s)""",
                (user["id"],title.strip(),description.strip(),quantity.strip(),pickup.strip(),expiry))
                st.success("Food offer published.")
                st.rerun()
    rows = execute("""SELECT f.*,u.name owner_name FROM food_listings f JOIN users u ON u.id=f.owner_id
                      WHERE f.status='available' AND f.owner_id<>%s ORDER BY f.created_at DESC""",
                   (user["id"],), fetch="all")
    if not rows: st.info("No food offers available.")
    for row in rows:
        with st.container(border=True):
            st.markdown(f"### {row['title']}")
            st.caption(f"Shared by {row['owner_name']} · Quantity: {row['quantity']}")
            st.write(row["description"])
            st.write(f"Pickup: {row['pickup_location']} · Available until: {row['available_until']}")
            if st.button("Request food", key=f"foodreq_{row['id']}"):
                try:
                    execute("INSERT INTO requests (food_listing_id,requester_id,owner_id,message) VALUES (%s,%s,%s,%s)",
                            (row["id"],user["id"],row["owner_id"],"I would like to collect this food."))
                    notify(row["owner_id"],"New food request",f"{user['name']} requested {row['title']}.")
                    st.success("Request sent.")
                    st.rerun()
                except Exception:
                    st.error("A request may already exist for this food offer.")
