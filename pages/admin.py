import streamlit as st
from database import execute

def show(user):
    if user.get("role") != "admin":
        st.error("Administrator access required.")
        return
    st.subheader("Admin dashboard")
    users = execute("SELECT id,name,email,role,status,created_at FROM users ORDER BY created_at DESC",fetch="all")
    st.dataframe(users,use_container_width=True)
    with st.form("user_admin"):
        user_id = st.number_input("User ID",min_value=1,step=1)
        status = st.selectbox("Set account status",["active","suspended"])
        submit = st.form_submit_button("Update account")
    if submit:
        if int(user_id) == int(user["id"]):
            st.error("You cannot change your own account status here.")
        else:
            execute("UPDATE users SET status=%s WHERE id=%s AND role<>'admin'",(status,int(user_id)))
            st.success("Account updated if the selected user exists and is not an administrator.")
            st.rerun()
    st.markdown("#### Listing moderation")
    listings = execute("SELECT id,title,status FROM listings ORDER BY created_at DESC LIMIT 100",fetch="all")
    st.dataframe(listings,use_container_width=True)
