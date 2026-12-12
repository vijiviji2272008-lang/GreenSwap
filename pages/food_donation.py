import streamlit as st

from database import supabase
from utils.helpers import notify


def show(user):

    st.subheader("Surplus Food Sharing")

    # --------------------------------
    # PUBLISH FOOD OFFER
    # --------------------------------

    with st.expander("＋ Share surplus food"):

        with st.form("food_form", clear_on_submit=True):

            title = st.text_input("Food name")

            description = st.text_area(
                "Description, ingredients and allergens"
            )

            quantity = st.text_input("Quantity")

            pickup = st.text_input("Pickup location")

            expiry = st.date_input(
                "Best before / available until"
            )

            submit = st.form_submit_button(
                "Publish food offer"
            )

        if submit:

            if (
                len(title.strip()) < 2
                or not quantity.strip()
                or not pickup.strip()
            ):

                st.error(
                    "Food name, quantity and pickup location are required."
                )

            else:

                try:

                    supabase.table("food_listings").insert({

                        "owner_id": user["id"],
                        "title": title.strip(),
                        "description": description.strip(),
                        "quantity": quantity.strip(),
                        "pickup_location": pickup.strip(),
                        "available_until": expiry.isoformat()

                    }).execute()

                    st.success("Food offer published!")

                    st.rerun()

                except Exception as exc:

                    st.error(
                        f"Could not publish food offer: {exc}"
                    )

    # --------------------------------
    # DISPLAY FOOD OFFERS
    # --------------------------------

    st.markdown("### Available Food Donations")

    try:

        response = (
            supabase.table("food_listings")
            .select("*")
            .eq("status", "available")
            .neq("owner_id", user["id"])
            .order("created_at", desc=True)
            .execute()
        )

        rows = response.data or []

    except Exception as exc:

        st.error(f"Could not load food offers: {exc}")

        return

    if not rows:

        st.info("No food offers available.")

        return

    # --------------------------------
    # FOOD OFFER CARDS
    # --------------------------------

    for row in rows:

        try:

            owner_response = (
                supabase.table("users")
                .select("name")
                .eq("id", row["owner_id"])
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

            st.markdown(f"### {row['title']}")

            st.caption(
                f"Shared by {owner_name} · "
                f"Quantity: {row['quantity']}"
            )

            st.write(row.get("description", ""))

            st.write(
                f"Pickup: {row['pickup_location']} · "
                f"Available until: {row['available_until']}"
            )

            # --------------------------------
            # REQUEST FOOD
            # --------------------------------

            if st.button(
                "Request food",
                key=f"foodreq_{row['id']}"
            ):

                try:

                    supabase.table("requests").insert({

                        "food_listing_id": row["id"],
                        "requester_id": user["id"],
                        "owner_id": row["owner_id"],
                        "message": "I would like to collect this food."

                    }).execute()

                    try:

                        notify(
                            row["owner_id"],
                            "New food request",
                            f"{user['name']} requested {row['title']}."
                        )

                    except Exception:

                        st.warning(
                            "Request sent, but notification could not be sent."
                        )

                    st.success("Request sent!")

                    st.rerun()

                except Exception as exc:

                    st.error(
                        f"Could not send request: {exc}"
                    )
