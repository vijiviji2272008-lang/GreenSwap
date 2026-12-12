import streamlit as st

from database import supabase
from utils.helpers import notify, log_impact


def get_listing_title(request):

    if request.get("listing_id"):
        response = (
            supabase.table("listings")
            .select("title")
            .eq("id", request["listing_id"])
            .limit(1)
            .execute()
        )

    elif request.get("food_listing_id"):
        response = (
            supabase.table("food_listings")
            .select("title")
            .eq("id", request["food_listing_id"])
            .limit(1)
            .execute()
        )

    else:
        return "Listing"

    data = response.data or []

    return data[0]["title"] if data else "Listing"


def get_user_name(user_id):

    response = (
        supabase.table("users")
        .select("name")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )

    data = response.data or []

    return data[0]["name"] if data else "GreenSwap User"


def show(user):

    st.subheader("My Requests")

    # --------------------------------
    # REQUESTS RECEIVED
    # --------------------------------

    st.markdown("#### Requests received")

    try:

        response = (
            supabase.table("requests")
            .select("*")
            .eq("owner_id", user["id"])
            .order("created_at", desc=True)
            .execute()
        )

        incoming = response.data or []

    except Exception as exc:

        st.error(f"Could not load received requests: {exc}")
        return

    if not incoming:
        st.info("You have not received requests.")

    for r in incoming:

        try:

            title = get_listing_title(r)
            requester_name = get_user_name(r["requester_id"])

            with st.container(border=True):

                st.write(
                    f"**{title}** — from {requester_name} "
                    f"· Status: **{r['status']}**"
                )

                # ACCEPT OR DECLINE
                if r["status"] == "pending":

                    c1, c2 = st.columns(2)

                    if c1.button(
                        "Accept",
                        key=f"accept_{r['id']}"
                    ):

                        try:

                            # Check that the listing is still available.
                            table_name = (
                                "listings"
                                if r.get("listing_id")
                                else "food_listings"
                            )

                            listing_id = (
                                r.get("listing_id")
                                or r.get("food_listing_id")
                            )

                            reserved = (
                                supabase.table(table_name)
                                .update({"status": "reserved"})
                                .eq("id", listing_id)
                                .eq("status", "available")
                                .execute()
                            )

                            if not reserved.data:
                                raise ValueError(
                                    "This listing is no longer available."
                                )

                            accepted = (
                                supabase.table("requests")
                                .update({"status": "accepted"})
                                .eq("id", r["id"])
                                .eq("owner_id", user["id"])
                                .eq("status", "pending")
                                .execute()
                            )

                            if not accepted.data:

                                # Restore availability if acceptance failed.
                                supabase.table(table_name).update(
                                    {"status": "available"}
                                ).eq("id", listing_id).eq(
                                    "status", "reserved"
                                ).execute()

                                raise ValueError(
                                    "This request is no longer pending."
                                )

                            notify(
                                r["requester_id"],
                                "Request accepted",
                                f"Your request for {title} was accepted."
                            )

                            st.success(
                                "Request accepted and listing reserved."
                            )

                            st.rerun()

                        except Exception as exc:

                            st.error(f"Could not accept request: {exc}")

                    if c2.button(
                        "Decline",
                        key=f"decline_{r['id']}"
                    ):

                        try:

                            declined = (
                                supabase.table("requests")
                                .update({"status": "declined"})
                                .eq("id", r["id"])
                                .eq("owner_id", user["id"])
                                .eq("status", "pending")
                                .execute()
                            )

                            if not declined.data:
                                raise ValueError(
                                    "Request is no longer pending."
                                )

                            notify(
                                r["requester_id"],
                                "Request declined",
                                f"Your request for {title} was declined."
                            )

                            st.success("Request declined.")
                            st.rerun()

                        except Exception as exc:

                            st.error(f"Could not decline request: {exc}")

                # MARK COMPLETED
                elif r["status"] == "accepted":

                    if st.button(
                        "Mark completed",
                        key=f"complete_{r['id']}"
                    ):

                        try:

                            completed = (
                                supabase.table("requests")
                                .update({"status": "completed"})
                                .eq("id", r["id"])
                                .eq("owner_id", user["id"])
                                .eq("status", "accepted")
                                .execute()
                            )

                            if not completed.data:
                                raise ValueError(
                                    "This request is no longer active."
                                )

                            item_type = (
                                "food"
                                if r.get("food_listing_id")
                                else "product"
                            )

                            item_id = (
                                r.get("food_listing_id")
                                or r.get("listing_id")
                            )

                            table_name = (
                                "food_listings"
                                if item_type == "food"
                                else "listings"
                            )

                            supabase.table(table_name).update(
                                {"status": "completed"}
                            ).eq("id", item_id).execute()

                            log_impact(
                                user["id"],
                                "shared",
                                item_type,
                                item_id
                            )

                            log_impact(
                                r["requester_id"],
                                "received",
                                item_type,
                                item_id
                            )

                            notify(
                                r["requester_id"],
                                "Exchange completed",
                                f"{title} was marked completed."
                            )

                            st.success("Marked completed.")
                            st.rerun()

                        except Exception as exc:

                            st.error(
                                f"Could not complete request: {exc}"
                            )

        except Exception as exc:

            st.error(f"Could not display request: {exc}")

    # --------------------------------
    # REQUESTS SENT
    # --------------------------------

    st.markdown("#### Requests you sent")

    try:

        response = (
            supabase.table("requests")
            .select("*")
            .eq("requester_id", user["id"])
            .order("created_at", desc=True)
            .execute()
        )

        sent = response.data or []

    except Exception as exc:

        st.error(f"Could not load your requests: {exc}")
        return

    if not sent:
        st.info("You have not sent any requests.")

    for r in sent:

        try:

            title = get_listing_title(r)

            st.write(
                f"• {title} — **{r['status']}**"
            )

        except Exception as exc:

            st.error(f"Could not display sent request: {exc}")
