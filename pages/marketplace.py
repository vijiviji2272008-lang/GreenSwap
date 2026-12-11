import streamlit as st
from database import execute
from utils.helpers import CATEGORIES, save_image, notify, image_display

def show(user):
    st.subheader("Community marketplace")
    with st.expander("＋ List a product"):
        with st.form("new_product", clear_on_submit=True):
            title = st.text_input("Product name")
            category = st.selectbox("Category", CATEGORIES)
            description = st.text_area("Description")
            condition = st.selectbox("Condition", ["New", "Like new", "Good", "Fair"])
            mode = st.selectbox("Offer type", ["Donation", "Exchange", "Sale"])
            price = st.number_input("Price (₹; 0 for donation/exchange)", min_value=0.0, step=10.0)
            photo = st.file_uploader("Photo (optional)", type=["jpg","jpeg","png","webp"])
            submit = st.form_submit_button("Publish listing")
        if submit:
            if len(title.strip()) < 3 or len(description.strip()) < 10:
                st.error("Add a title (3+ characters) and description (10+ characters).")
            else:
                try:
                    path = save_image(photo)
                    execute("""INSERT INTO listings
                    (owner_id,title,category,description,item_condition,listing_type,price,image_path)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (user["id"], title.strip(), category, description.strip(), condition, mode,
                     price if mode == "Sale" else 0, path))
                    st.success("Your listing is live.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not publish listing: {exc}")
    items = execute("""SELECT l.*,u.name owner_name FROM listings l JOIN users u ON u.id=l.owner_id
                       WHERE l.status='available' AND l.owner_id<>%s ORDER BY l.created_at DESC""",
                    (user["id"],), fetch="all")
    if not items:
        st.info("No available products yet.")
    for item in items:
        with st.container(border=True):
            a,b = st.columns([1,2])
            with a: image_display(item.get("image_path"))
            with b:
                st.markdown(f"### {item['title']}")
                st.caption(f"{item['category']} · {item['item_condition']} · {item['listing_type']} · by {item['owner_name']}")
                st.write(item["description"])
                if item["listing_type"] == "Sale": st.write(f"₹{item['price']:.2f}")
                if st.button("Request item", key=f"req_{item['id']}"):
                    try:
                        execute("INSERT INTO requests (listing_id,requester_id,owner_id,message) VALUES (%s,%s,%s,%s)",
                                (item["id"], user["id"], item["owner_id"], "I would like this item."))
                        notify(item["owner_id"], "New product request", f"{user['name']} requested {item['title']}.")
                        st.success("Request sent.")
                        st.rerun()
                    except Exception as exc:
                        st.error("You may already have an active request for this listing." if getattr(exc,"errno",None)==1062 else f"Request failed: {exc}")
