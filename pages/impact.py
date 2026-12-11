import streamlit as st
from database import execute

def show(user):
    st.subheader("Community impact")
    stats = execute("""SELECT event_type,COUNT(*) total FROM impact_events
                       WHERE user_id=%s GROUP BY event_type""",(user["id"],),fetch="all")
    totals = {x["event_type"]:x["total"] for x in stats}
    a,b = st.columns(2)
    a.metric("Items shared",totals.get("shared",0))
    b.metric("Items received",totals.get("received",0))
    st.caption("These are counts of recorded completed exchanges, not independently verified carbon or waste savings.")
    events = execute("""SELECT event_type,item_type,notes,created_at FROM impact_events
                        WHERE user_id=%s ORDER BY created_at DESC LIMIT 50""",(user["id"],),fetch="all")
    if events: st.dataframe(events,use_container_width=True)
