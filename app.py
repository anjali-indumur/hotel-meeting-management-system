"""Streamlit interface. Run with: streamlit run app.py"""
import hmac
import os
from datetime import date, time

import streamlit as st

import database as db

st.set_page_config(page_title="Hotel Meeting Management", page_icon="🏨", layout="wide")
db.init_db()

st.title("🏨 Hotel Meeting Management System")
page = st.sidebar.radio("Menu", ["Rooms", "Book a Room", "My Bookings", "Admin"])
rooms = db.list_rooms()

if page == "Rooms":
    st.subheader("Available meeting rooms")
    for col, room in zip(st.columns(3) * len(rooms), rooms):
        with col.container(border=True):
            st.markdown(f"### {room['name']}")
            st.write(f"**Capacity:** {room['capacity']} people")
            st.write(f"**Rate:** ₹{room['rate_per_hour']:,.0f} per hour")
            st.caption(room["amenities"])

elif page == "Book a Room":
    st.subheader("Book a room")
    by_id = {r["id"]: r for r in rooms}
    room_id = st.selectbox(
        "Room", list(by_id),
        format_func=lambda i: f"{by_id[i]['name']} (up to {by_id[i]['capacity']})",
    )
    with st.form("booking"):
        name = st.text_input("Your name")
        email = st.text_input("Email")
        day = st.date_input("Date", min_value=date.today())
        c1, c2 = st.columns(2)
        start = c1.time_input("Start time", time(10, 0))
        end = c2.time_input("End time", time(11, 0))
        attendees = st.number_input("Attendees", min_value=1, value=5, step=1)
        if st.form_submit_button("Confirm booking"):
            try:
                booking_id, cost = db.create_booking(
                    room_id, name, email, day, start, end, int(attendees))
                st.success(f"Booking #{booking_id} confirmed. Total: ₹{cost:,.2f}")
            except ValueError as err:
                st.error(str(err))

elif page == "My Bookings":
    st.subheader("My bookings")
    email = st.text_input("Enter the email used for booking")
    if email:
        bookings = db.list_bookings(email=email)
        if not bookings:
            st.info("No bookings found for this email.")
        else:
            st.dataframe(bookings, hide_index=True)
            active = [b["id"] for b in bookings if b["status"] == "Confirmed"]
            if active:
                booking_id = st.selectbox("Booking to cancel", active)
                if st.button("Cancel booking"):
                    db.cancel_booking(booking_id, email=email)
                    st.rerun()

else:
    st.subheader("Admin dashboard")
    admin_password = os.getenv("ADMIN_PASSWORD")
    if not admin_password:
        st.warning("Admin page is disabled. Set the ADMIN_PASSWORD environment variable.")
        st.stop()
    entered = st.text_input("Admin password", type="password")
    if not hmac.compare_digest(entered.encode(), admin_password.encode()):
        if entered:
            st.error("Wrong password.")
        st.stop()

    bookings = db.list_bookings()
    confirmed = [b for b in bookings if b["status"] == "Confirmed"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Rooms", len(rooms))
    c2.metric("Confirmed bookings", len(confirmed))
    c3.metric("Booking value", f"₹{sum(b['total_cost'] for b in confirmed):,.0f}")

    st.markdown("#### All bookings")
    st.dataframe(bookings, hide_index=True)
    if confirmed:
        booking_id = st.selectbox("Booking to cancel", [b["id"] for b in confirmed])
        if st.button("Cancel booking"):
            db.cancel_booking(booking_id)
            st.rerun()

    st.markdown("#### Add a room")
    with st.form("add_room", clear_on_submit=True):
        name = st.text_input("Room name")
        capacity = st.number_input("Capacity", min_value=1, value=20)
        rate = st.number_input("Rate per hour (₹)", min_value=0.0, value=1000.0)
        amenities = st.text_input("Amenities")
        if st.form_submit_button("Add room"):
            try:
                db.add_room(name, int(capacity), rate, amenities)
                st.rerun()
            except ValueError as err:
                st.error(str(err))
