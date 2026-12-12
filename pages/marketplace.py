import streamlit as st

from database import supabase
from utils.helpers import CATEGORIES, save_image, notify, image_display


def show(user):

    st.subheader("Community Marketplace")

    # --------------------------------
    # CREATE PRODUCT LISTING
    # --------------------------------

    with st.expander("＋ List a product"):

        with st.form("new_product", clear_on_submit=True):

            title = st.text_input("Product name")

            category = st.selectbox("Category", CATEGORIES)

            description = st.text_area("Description")

            condition = st.selectbox(
                "Condition",
                ["New", "Like new", "Good", "Fair"]
            )

            mode = st.selectbox(
                "Offer type",
                ["Donation", "Exchange", "Sale"]
            )

            price = st.number_input(
                "Price (₹; 0 for donation/exchange)",
                min_value=0.0,
                step=10.0
            )

            photo = st.file_uploader(
                "Photo (optional)",
                type=["jpg", "jpeg", "png", "webp"]
            )

            submit = st.form_submit_button("Publish listing")

        if submit:

            if len(title.strip()) < 3 or len(description.strip()) < 10:

                st.error(
                    "Add a title (3+ characters) and description (10+ characters)."
                )

            else:

                try:

                    path = save_image(photo)

                    supabase.table("listings").insert({
                        "owner_id": user["id"],
                        "title": title.strip(),
                        "category": category,
                        "description": description.strip(),
                        "item_condition": condition,
                        "listing_type": mode,
                        "price": price if mode == "Sale" else 0,
                        "image_path": path
                    }).execute()

                    st.success("Your listing is live!")

                    st.rerun()

                except Exception as exc:

                    st.error(f"Could not publish listing: {exc}")

    # --------------------------------
    # DISPLAY AVAILABLE PRODUCTS
    # --------------------------------

    st.markdown("### Available Products")

    try:

        response = (
            supabase.table("listings")
            .select("*")
            .eq("status", "available")
            .neq("owner_id", user["id"])
            .order("created_at", desc=True)
            .execute()
        )

        items = response.data or []

    except Exception as exc:

        st.error(f"Could not load products: {exc}")
        return

    if not items:

        st.info("No available products yet.")

        return

    # --------------------------------
    # PRODUCT CARDS
    # --------------------------------

    for item in items:

        try:

            owner_response = (
                supabase.table("users")
                .select("name")
                .eq("id", item["owner_id"])
                .limit(1)
                .execute()
            )

            owner_data = owner_response.data or []

            owner_name = (
                owner_data[0]["name"]
                if owner_data else "GreenSwap User"
            )

        except Exception:

            owner_name = "GreenSwap User"

        with st.container(border=True):

            a, b = st.columns([1, 2])

            with a:

                image_display(item.get("image_path"))

            with b:

                st.markdown(f"### {item['title']}")

                st.caption(
                    f"{item['category']} · "
                    f"{item['item_condition']} · "
                    f"{item['listing_type']} · "
                    f"by {owner_name}"
                )

                st.write(item["description"])

                if item["listing_type"] == "Sale":

                    st.write(f"₹{item['price']:.2f}")

                if st.button(
                    "Request item",
                    key=f"req_{item['id']}"
                ):

                    try:

                        supabase.table("requests").insert({
                            "listing_id": item["id"],
                            "requester_id": user["id"],
                            "owner_id": item["owner_id"],
                            "message": "I would like this item."
                        }).execute()

                        # Send notification separately
                        try:

                            notify(
                                item["owner_id"],
                                "New product request",
                                f"{user['name']} requested {item['title']}."
                            )

                        except Exception:

                            st.warning(
                                "Request sent, but notification could not be sent."
                            )

                        st.success("Request sent!")

                        st.rerun()

                    except Exception as exc:

                        st.error(f"Request failed: {exc}")
