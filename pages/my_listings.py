import streamlit as st

from database import supabase


def show(user):

    st.subheader("My Listings")

    # --------------------------------
    # PRODUCT LISTINGS
    # --------------------------------

    st.markdown("#### 🛍️ My Products")

    try:

        response = (
            supabase.table("listings")
            .select("*")
            .eq("owner_id", user["id"])
            .order("created_at", desc=True)
            .execute()
        )

        products = response.data or []

    except Exception as exc:

        st.error(f"Could not load product listings: {exc}")
        products = []

    if not products:
        st.info("You haven't published any products yet.")

    for item in products:

        with st.container(border=True):

            st.write(
                f"**{item['title']}** · Status: **{item['status']}**"
            )

            if item["status"] == "available":

                if st.button(
                    "Remove listing",
                    key=f"delp_{item['id']}"
                ):

                    try:

                        supabase.table("listings").update({
                            "status": "removed"
                        }).eq(
                            "id", item["id"]
                        ).eq(
                            "owner_id", user["id"]
                        ).eq(
                            "status", "available"
                        ).execute()

                        st.success("Product listing removed.")
                        st.rerun()

                    except Exception as exc:

                        st.error(f"Could not remove listing: {exc}")

    # --------------------------------
    # FOOD LISTINGS
    # --------------------------------

    st.markdown("#### 🍱 My Food Offers")

    try:

        response = (
            supabase.table("food_listings")
            .select("*")
            .eq("owner_id", user["id"])
            .order("created_at", desc=True)
            .execute()
        )

        foods = response.data or []

    except Exception as exc:

        st.error(f"Could not load food offers: {exc}")
        foods = []

    if not foods:
        st.info("You haven't published any food offers yet.")

    for item in foods:

        with st.container(border=True):

            st.write(
                f"**{item['title']}** · Status: **{item['status']}**"
            )

            if item["status"] == "available":

                if st.button(
                    "Remove offer",
                    key=f"delf_{item['id']}"
                ):

                    try:

                        supabase.table("food_listings").update({
                            "status": "removed"
                        }).eq(
                            "id", item["id"]
                        ).eq(
                            "owner_id", user["id"]
                        ).eq(
                            "status", "available"
                        ).execute()

                        st.success("Food offer removed.")
                        st.rerun()

                    except Exception as exc:

                        st.error(f"Could not remove food offer: {exc}")
