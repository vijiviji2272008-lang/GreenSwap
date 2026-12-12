import streamlit as st

from database import supabase


def show(user):

    st.subheader("🌍 Community Impact")

    # --------------------------------
    # LOAD IMPACT STATISTICS
    # --------------------------------

    try:

        response = (
            supabase.table("impact_events")
            .select("event_type")
            .eq("user_id", user["id"])
            .execute()
        )

        stats = response.data or []

    except Exception as exc:

        st.error(f"Could not load impact statistics: {exc}")
        return

    totals = {
        "shared": 0,
        "received": 0
    }

    for event in stats:

        event_type = event.get("event_type")

        if event_type in totals:
            totals[event_type] += 1

    # --------------------------------
    # DISPLAY METRICS
    # --------------------------------

    a, b = st.columns(2)

    a.metric(
        "🌱 Items Shared",
        totals["shared"]
    )

    b.metric(
        "♻️ Items Received",
        totals["received"]
    )

    st.caption(
        "These are counts of recorded completed exchanges, "
        "not independently verified carbon or waste savings."
    )

    # --------------------------------
    # RECENT ACTIVITY
    # --------------------------------

    st.markdown("### Recent Activity")

    try:

        response = (
            supabase.table("impact_events")
            .select("event_type,item_type,notes,created_at")
            .eq("user_id", user["id"])
            .order("created_at", desc=True)
            .limit(50)
            .execute()
        )

        events = response.data or []

    except Exception as exc:

        st.error(f"Could not load activity history: {exc}")
        return

    if events:

        st.dataframe(
            events,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No environmental activities recorded yet. "
            "Complete an exchange to start tracking your impact!"
        )
