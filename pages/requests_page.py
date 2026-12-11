import streamlit as st
from database import execute
from utils.helpers import notify, log_impact

def show(user):
    st.subheader("Requests")
    incoming = execute("""SELECT r.*,u.name requester_name,l.title product_title,f.title food_title
        FROM requests r JOIN users u ON u.id=r.requester_id
        LEFT JOIN listings l ON l.id=r.listing_id LEFT JOIN food_listings f ON f.id=r.food_listing_id
        WHERE r.owner_id=%s ORDER BY r.created_at DESC""", (user["id"],), fetch="all")
    st.markdown("#### Requests received")
    if not incoming: st.info("You have not received requests.")
    for r in incoming:
        title = r.get("product_title") or r.get("food_title") or "Listing"
        with st.container(border=True):
            st.write(f"**{title}** — from {r['requester_name']} · Status: **{r['status']}**")
            if r["status"] == "pending":
                c1,c2 = st.columns(2)
                if c1.button("Accept", key=f"accept_{r['id']}"):
                    try:
                        conn = __import__("database").get_connection()
                        cur = conn.cursor()
                        cur.execute("SELECT status FROM requests WHERE id=%s FOR UPDATE",(r["id"],))
                        state = cur.fetchone()
                        if not state or state[0] != "pending": raise ValueError("Request is no longer pending.")
                        if r["listing_id"]:
                            cur.execute("UPDATE listings SET status='reserved' WHERE id=%s AND status='available'",(r["listing_id"],))
                        else:
                            cur.execute("UPDATE food_listings SET status='reserved' WHERE id=%s AND status='available'",(r["food_listing_id"],))
                        if cur.rowcount != 1: raise ValueError("This listing is no longer available.")
                        cur.execute("UPDATE requests SET status='accepted' WHERE id=%s",(r["id"],))
                        conn.commit()
                        notify(r["requester_id"],"Request accepted",f"Your request for {title} was accepted.")
                        st.success("Request accepted and listing reserved.")
                        st.rerun()
                    except Exception as exc:
                        try: conn.rollback()
                        except Exception: pass
                        st.error(str(exc))
                    finally:
                        try: cur.close(); conn.close()
                        except Exception: pass
                if c2.button("Decline", key=f"decline_{r['id']}"):
                    execute("UPDATE requests SET status='declined' WHERE id=%s AND status='pending'",(r["id"],))
                    notify(r["requester_id"],"Request declined",f"Your request for {title} was declined.")
                    st.rerun()
            elif r["status"] == "accepted":
                if st.button("Mark completed", key=f"complete_{r['id']}"):
                    execute("UPDATE requests SET status='completed' WHERE id=%s AND status='accepted'",(r["id"],))
                    if r["listing_id"]:
                        execute("UPDATE listings SET status='completed' WHERE id=%s",(r["listing_id"],))
                    else:
                        execute("UPDATE food_listings SET status='completed' WHERE id=%s",(r["food_listing_id"],))
                    log_impact(user["id"],"shared","food" if r["food_listing_id"] else "product",r["food_listing_id"] or r["listing_id"])
                    log_impact(r["requester_id"],"received","food" if r["food_listing_id"] else "product",r["food_listing_id"] or r["listing_id"])
                    notify(r["requester_id"],"Exchange completed",f"{title} was marked completed.")
                    st.success("Marked completed.")
                    st.rerun()
    st.markdown("#### Requests you sent")
    sent = execute("""SELECT r.*,l.title product_title,f.title food_title FROM requests r
        LEFT JOIN listings l ON l.id=r.listing_id LEFT JOIN food_listings f ON f.id=r.food_listing_id
        WHERE r.requester_id=%s ORDER BY r.created_at DESC""",(user["id"],),fetch="all")
    if not sent: st.info("You have not sent any requests.")
    for r in sent:
        st.write(f"• {r.get('product_title') or r.get('food_title') or 'Listing'} — **{r['status']}**")
