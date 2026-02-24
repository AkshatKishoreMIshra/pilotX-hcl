# 🎫 EventX – Online Event Ticket Booking Platform

A **full-stack event management solution** with seamless ticket booking, featuring a **FastAPI backend** and an **interactive Streamlit frontend**.

Manage venues, events, tickets, and users—all in one place.

---

## 🚀 Features

### **🌐 Streamlit Frontend**

* **Role-Based Dashboards** – Customized views for **Admin**, **Organizer**, **Customer**, **Entry Manager**, and **Support**.
* **Seat Mapping** – Interactive grid for seat selection and booking.
* **Real-Time Pricing** – Dynamic price calculation during checkout.
* **Ticket Wallet** – View and manage purchased tickets with **unique codes**.
* **Support & Refunds** – Raise support cases and track refunds within the app.

### **⚡ FastAPI Backend**

* **Role-Based Access Control (RBAC)** – Enforced via custom dependencies/middleware.
* **Header-Based Authentication** – Uses `X-User-ID` and `X-Role` for session simulation.
* **Business Logic Enforcement**:

  * Booking allowed only for **upcoming events**.
  * Automatic ticket invalidation after the **event date**.
  * Enforces **max tickets per user**.
  * Refunds allowed **pre-event only**.
  * **Ticket validation** and **entry logging** at gates.

---

## 🛠️ Tech Stack

* **Frontend**: Streamlit, Requests, Pandas
* **Backend**: FastAPI, SQLAlchemy (SQLite), Pydantic
* **Security**: Bcrypt for password hashing

---

## 📂 Project Structure

```text
.
├── app/
│   ├── main.py            # FastAPI entry point
│   ├── database.py        # SQLite + SQLAlchemy setup
│   ├── models/            # Database models
│   ├── schemas/           # Pydantic schemas
│   ├── routers/           # Route logic split by role
│   ├── services/          # Core business services
│   └── seed.py            # Database seeding script
├── streamlit_app.py       # Streamlit frontend
├── requirements.txt       # Python dependencies
└── event_booking.db       # SQLite database file
```

---

## ⚙️ Setup & Installation

### 1️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 2️⃣ Seed the database

Populate the platform with **venues** (MSG, O2 Arena), **events** (Coldplay), and **users**:

```bash
python -m app.seed
```

### 3️⃣ Run the platform

Run **two terminals** simultaneously:

**Terminal 1 – Backend:**

```bash
uvicorn app.main:app --reload
```

**Terminal 2 – Frontend:**

```bash
streamlit run streamlit_app.py
```

---

## 🔑 Testing Credentials

All users use **password**: `password123`

| Role              | Email                 | Purpose                        |
| ----------------- | --------------------- | ------------------------------ |
| **Admin**         | `admin@event.com`     | Create venues & events         |
| **Organizer**     | `organizer@event.com` | Manage seats & event closures  |
| **Customer**      | `customer@event.com`  | Book tickets & request refunds |
| **Entry Manager** | `entry@event.com`     | Validate tickets at the gate   |
| **Support**       | `support@event.com`   | Handle ticket/support cases    |

---

## 🛡️ API Authentication

Authentication is simulated via **HTTP headers**:

* `X-User-ID` → Numeric user ID
* `X-Role` → User role (e.g., `customer`)

---

## 📜 Business Rules

1. **Seat Booking** – Seats cannot be double-booked; booking is **atomic**.
2. **Refunds** – Only allowed **before event date**, freeing the seat and cancelling the ticket.
3. **Ticket Validation** – Entry managers mark tickets as **USED**, preventing re-entry.
4. **Capacity Limit** – Organizers cannot create more seats than the venue’s total capacity.

---


