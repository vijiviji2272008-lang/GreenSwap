import streamlit as st

from database import supabase


def show(user):

    # --------------------------------
    # ADMIN ACCESS CHECK
    # --------------------------------

    if user.get("role") != "admin":

        st.error("Administrator access required.")
        return

    st.subheader("🛡️ Admin Dashboard")

    # --------------------------------
    # USER MANAGEMENT
    # --------------------------------

    st.markdown("### 👥 User Management")

    try:

        response = (
            supabase.table("users")
            .select("id,name,email,role,status,created_at")
            .order("created_at", desc=True)
            .execute()
        )

        users = response.data or []

        st.dataframe(
            users,
            use_container_width=True,
            hide_index=True
        )

    except Exception as exc:

        st.error(f"Could not load users: {exc}")

    # --------------------------------
    # UPDATE USER STATUS
    # --------------------------------

    st.markdown("### ⚙️ Manage User Accounts")

    with st.form("user_admin"):

        user_id = st.text_input(
            "Enter User UUID"
        )

        status = st.selectbox(
            "Set account status",
            ["active", "suspended"]
        )

        submit = st.form_submit_button(
            "Update Account"
        )

    if submit:

        user_id = user_id.strip()

        if not user_id:

            st.error("Please enter a User UUID.")

        elif user_id == str(user["id"]):

            st.error(
                "You cannot change your own account status here."
            )

        else:

            try:

                result = (
                    supabase.table("users")
                    .update({"status": status})
                    .eq("id", user_id)
                    .neq("role", "admin")
                    .execute()
                )

                if result.data:

                    st.success("User account updated successfully.")

                else:

                    st.warning(
                        "User not found or administrator accounts cannot be modified."
                    )

                st.rerun()

            except Exception as exc:

                st.error(f"Could not update account: {exc}")

    # --------------------------------
    # LISTING MODERATION
    # --------------------------------

    st.markdown("### 📦 Listing Moderation")

    try:

        response = (
            supabase.table("listings")
            .select("id,title,status")
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        )

        listings = response.data or []

        if listings:

            st.dataframe(
                listings,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No product listings available.")

    except Exception as exc:

        st.error(f"Could not load listings: {exc}")
