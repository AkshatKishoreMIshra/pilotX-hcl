import streamlit as st
import requests
import pandas as pd
import json
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="EventX - Pro Booking Platform", layout="wide")

# --- Session State Management ---
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'role' not in st.session_state:
    st.session_state.role = None
if 'name' not in st.session_state:
    st.session_state.name = None
if 'email' not in st.session_state:
    st.session_state.email = None

def get_headers():
    return {
        "X-User-ID": str(st.session_state.user_id),
        "X-Role": st.session_state.role
    }

def logout():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

# --- API Helpers ---
def make_request(method, endpoint, data=None, params=None):
    url = f"{BASE_URL}{endpoint}"
    headers = get_headers() if st.session_state.user_id else {}
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, params=params)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=data)
        elif method == "PATCH":
            response = requests.patch(url, headers=headers, json=data)
        
        if response.status_code == 401:
            st.error("Session expired or unauthorized. Please login.")
            return None
        return response
    except Exception as e:
        st.error(f"API Connection Error: {e}")
        return None

# --- UI Components ---
def login_page():
    st.title("🎫 EventX Login")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Login")
        login_email = st.text_input("Email", key="l_email")
        login_password = st.text_input("Password", type="password", key="l_pass")
        if st.button("Login", use_container_width=True):
            resp = requests.post(f"{BASE_URL}/auth/login", json={"email": login_email, "password": login_password})
            if resp.status_code == 200:
                data = resp.json()
                st.session_state.user_id = data['user_id']
                st.session_state.role = data['role']
                st.session_state.name = data['name']
                st.session_state.email = data['email']
                st.success(f"Welcome back, {data['name']}!")
                st.rerun()
            else:
                st.error("Invalid credentials")

    with col2:
        st.subheader("Signup")
        s_name = st.text_input("Name", key="s_name")
        s_email = st.text_input("Email", key="s_email")
        s_pass = st.text_input("Password", type="password", key="s_pass")
        s_role = st.selectbox("Role", ["customer", "organizer", "admin", "entry_manager", "support"], key="s_role")
        if st.button("Signup", use_container_width=True):
            payload = {"name": s_name, "email": s_email, "password": s_pass, "role": s_role}
            resp = requests.post(f"{BASE_URL}/auth/signup", json=payload)
            if resp.status_code == 200:
                st.success("Account created! Please login.")
            else:
                st.error(resp.json().get('detail', "Signup failed"))

# --- Admin Dashboard ---
def admin_dashboard():
    st.header("🛡️ Admin Control Panel")
    tab1, tab2, tab3 = st.tabs(["Venues", "Events", "Settings"])
    
    with tab1:
        st.subheader("Add New Venue")
        with st.form("add_venue"):
            v_name = st.text_input("Venue Name")
            v_city = st.text_input("City")
            v_addr = st.text_input("Address")
            v_cap = st.number_input("Capacity", min_value=1)
            if st.form_submit_button("Create Venue"):
                resp = make_request("POST", "/admin/venues", {"name": v_name, "city": v_city, "address": v_addr, "total_capacity": v_cap})
                if resp and resp.status_code == 200:
                    st.success("Venue created successfully!")

    with tab2:
        st.subheader("Add New Event")
        # Fetch venues for selectbox
        # For simplicity in demo, we ask for ID, or we could fetch and list
        with st.form("add_event"):
            e_name = st.text_input("Event Name")
            e_cat = st.text_input("Category")
            e_date = st.date_input("Date")
            e_time = st.time_input("Time")
            e_price = st.number_input("Price", min_value=0.0)
            e_max = st.number_input("Max Tickets Per User", min_value=1, value=5)
            e_venue_id = st.number_input("Venue ID", min_value=1)
            if st.form_submit_button("Create Event"):
                dt = datetime.combine(e_date, e_time).isoformat()
                payload = {
                    "name": e_name, "category": e_cat, "event_date": dt,
                    "ticket_price": e_price, "max_tickets_per_user": e_max, "venue_id": e_venue_id
                }
                resp = make_request("POST", "/admin/events", payload)
                if resp and resp.status_code == 200:
                    st.success("Event created successfully!")

        st.divider()
        st.subheader("Update Event Status")
        up_e_id = st.number_input("Event ID to Update", min_value=1)
        up_status = st.selectbox("New Status", ["upcoming", "closed", "cancelled"])
        if st.button("Update Status"):
            resp = make_request("PATCH", f"/admin/events/{up_e_id}/status", {"status": up_status})
            if resp and resp.status_code == 200:
                st.success(f"Status updated to {up_status}")

# --- Organizer Dashboard ---
def organizer_dashboard():
    st.header("🎡 Organizer Dashboard")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Initialize Seats")
        event_id = st.number_input("Event ID", min_value=1)
        seat_count = st.number_input("Number of Seats to Add", min_value=1)
        if st.button("Create Seats"):
            resp = make_request("POST", f"/organizer/events/{event_id}/seats", {"event_id": event_id, "seat_count": int(seat_count)})
            if resp and resp.status_code == 200:
                st.success(f"Generated {seat_count} seats!")
            else:
                 st.error(resp.json().get('detail', "Failed to create seats"))

    with col2:
        st.subheader("Booking Summary")
        sum_e_id = st.number_input("View Summary for Event ID", min_value=1)
        if st.button("Get Summary"):
            resp = make_request("GET", f"/organizer/events/{sum_e_id}/booking-summary")
            if resp and resp.status_code == 200:
                data = resp.json()
                st.json(data)
                st.metric("Total Revenue", f"${data['total_revenue']}")
            else:
                st.error("Could not fetch summary")

    st.divider()
    st.subheader("Close Event Bookings")
    close_e_id = st.number_input("Close Bookings for Event ID", min_value=1)
    if st.button("Close Bookings"):
        resp = make_request("POST", f"/organizer/events/{close_e_id}/close-bookings")
        if resp and resp.status_code == 200:
            st.success("Bookings closed.")

# --- Customer Dashboard ---
def customer_dashboard():
    st.header(f"👋 Welcome, {st.session_state.name}")
    
    menu = st.sidebar.radio("Navigation", ["Explore Events", "My Tickets", "Support & Refunds"])
    
    if menu == "Explore Events":
        st.subheader("Upcoming Events")
        resp = make_request("GET", "/customer/events/upcoming")
        if resp and resp.status_code == 200:
            events = resp.json()
            if not events:
                st.info("No upcoming events found.")
            else:
                for ev in events:
                    with st.expander(f"📅 {ev['name']} - {ev['category']} (${ev['ticket_price']})"):
                        col_a, col_b = st.columns([2, 1])
                        with col_a:
                            st.write(f"**Date:** {ev['event_date']}")
                            st.write(f"**Price:** ${ev['ticket_price']}")
                        with col_b:
                            if st.button("Select Seats", key=f"sel_{ev['id']}"):
                                st.session_state.selected_event = ev
                                st.rerun()

        if 'selected_event' in st.session_state:
            ev = st.session_state.selected_event
            st.divider()
            st.subheader(f"Booking: {ev['name']}")
            
            # Seat Selection
            seat_resp = make_request("GET", f"/customer/events/{ev['id']}/seats")
            if seat_resp and seat_resp.status_code == 200:
                seats = seat_resp.json()
                
                selected_seats = []
                cols = st.columns(8) # 8 seats per row grid
                for i, seat in enumerate(seats):
                    color = "green" if seat['status'] == "available" else "red"
                    disabled = seat['status'] != "available"
                    
                    with cols[i % 8]:
                        if st.checkbox(f"{seat['seat_number']}", key=f"seat_{seat['id']}", disabled=disabled):
                            selected_seats.append(seat['id'])
                
                if selected_seats:
                    total = len(selected_seats) * ev['ticket_price']
                    st.write(f"**Selected:** {len(selected_seats)} seats")
                    st.write(f"**Total Price:** ${total}")
                    
                    payment_mode = st.selectbox("Payment Mode", ["Credit Card", "UPI", "Wallet"])
                    
                    if st.button("Proceed to Checkout"):
                        order_resp = make_request("POST", "/customer/orders", {
                            "event_id": ev['id'],
                            "seat_ids": selected_seats,
                            "payment_mode": payment_mode
                        })
                        if order_resp and order_resp.status_code == 200:
                            order = order_resp.json()
                            st.success("Order Created! Simulating Payment...")
                            
                            pay_resp = make_request("POST", f"/customer/orders/{order['id']}/payment-simulate")
                            if pay_resp and pay_resp.status_code == 200:
                                st.balloons()
                                st.success("Booking Confirmed! Check 'My Tickets' section.")
                                del st.session_state.selected_event
                            else:
                                st.error("Payment Simulation Failed")
                        else:
                             st.error(order_resp.json().get('detail', "Order failed"))

    elif menu == "My Tickets":
        st.subheader("Your Tickets")
        resp = make_request("GET", "/customer/tickets")
        if resp and resp.status_code == 200:
            tickets = resp.json()
            if not tickets:
                st.info("No tickets found.")
            else:
                for t in tickets:
                    st.info(f"🎟️ Ticket: {t['ticket_code']} | Seat: {t['seat_id']} | Status: {t['status']}")
        
    elif menu == "Support & Refunds":
        st.subheader("Raise Support Case")
        with st.form("support_f"):
            subj = st.text_input("Subject")
            desc = st.text_area("Description")
            if st.form_submit_button("Raise Ticket"):
                make_request("POST", "/customer/support", {"subject": subj, "description": desc})
                st.success("Support case raised!")

        st.divider()
        st.subheader("Request Refund")
        order_id = st.number_input("Order ID", min_value=1)
        reason = st.text_area("Reason for Refund")
        if st.button("Submit Refund Request"):
            resp = make_request("POST", "/customer/refunds", {"order_id": order_id, "reason": reason})
            if resp and resp.status_code == 200:
                st.success("Refund request submitted.")
            else:
                st.error(resp.json().get('detail', "Refund failed"))

# --- Entry Manager Dashboard ---
def entry_dashboard():
    st.header("🚪 Entry Gate Control")
    st.write("Scan or enter ticket code to validate entry.")
    
    ticket_code = st.text_input("Enter Ticket Code")
    if st.button("Validate & Mark Used"):
        resp = make_request("POST", f"/entry-manager/tickets/validate/{ticket_code}")
        if resp and resp.status_code == 200:
            data = resp.json()
            if data['is_valid']:
                st.success(f"✅ VALID: {data['event_name']} | Seat: {data['seat_number']}")
                if st.button("Confirm Entry (Mark as Used)"):
                    mark_resp = make_request("POST", f"/entry-manager/tickets/{data['ticket_id']}/mark-used")
                    if mark_resp and mark_resp.status_code == 200:
                        st.success("Ticket marked as USED.")
            else:
                st.error(f"❌ INVALID: {data['message']}")

# --- Support Dashboard ---
def support_dashboard():
    st.header("🎧 Support Management")
    
    st.subheader("Active Support Cases")
    resp = make_request("GET", "/support/cases")
    if resp and resp.status_code == 200:
        cases = resp.json()
        df = pd.DataFrame(cases)
        st.dataframe(df)
        
        case_id = st.number_input("Select Case ID to Update", min_value=1)
        new_status = st.selectbox("Update Status", ["open", "in_progress", "closed"])
        res_note = st.text_area("Resolution Note")
        if st.button("Update Case"):
            make_request("PATCH", f"/support/cases/{case_id}", {"status": new_status, "resolution_note": res_note})
            st.success("Case updated!")

    st.divider()
    st.subheader("Refund Requests")
    refund_resp = make_request("GET", "/support/refunds")
    if refund_resp and refund_resp.status_code == 200:
        refunds = refund_resp.json()
        st.table(refunds)
        
        ref_id = st.number_input("Refund Request ID", min_value=1)
        ref_status = st.selectbox("Action", ["approved", "rejected"])
        ref_note = st.text_area("Refund Note")
        if st.button("Process Refund"):
            resp = make_request("POST", f"/support/refunds/{ref_id}/process", {"status": ref_status, "resolution_note": ref_note})
            if resp and resp.status_code == 200:
                st.success(f"Refund {ref_status}")
            else:
                st.error("Failed to process refund")

# --- Main App Logic ---
if not st.session_state.user_id:
    login_page()
else:
    st.sidebar.title("EventX")
    st.sidebar.info(f"Logged in as: **{st.session_state.name}**\nRole: `{st.session_state.role}`")
    
    if st.sidebar.button("Logout"):
        logout()
        
    role = st.session_state.role
    if role == "admin":
        admin_dashboard()
    elif role == "organizer":
        organizer_dashboard()
    elif role == "customer":
        customer_dashboard()
    elif role == "entry_manager":
        entry_dashboard()
    elif role == "support":
        support_dashboard()
