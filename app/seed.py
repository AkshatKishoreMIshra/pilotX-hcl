from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.models import User, UserRole, Venue, Event, EventStatus, SupportCase, SupportStatus, RefundRequest, RefundStatus, Seat, SeatStatus
from app.utils.security import get_password_hash
import datetime

def seed_data():
    db = SessionLocal()
    
    print("Seeding Users...")
    users = [
        {"name": "Admin User", "email": "admin@event.com", "password": "password123", "role": UserRole.ADMIN},
        {"name": "Rock Events Inc", "email": "organizer@event.com", "password": "password123", "role": UserRole.ORGANIZER},
        {"name": "Alice Smith", "email": "customer@event.com", "password": "password123", "role": UserRole.CUSTOMER},
        {"name": "Bob Johnson", "email": "bob@gmail.com", "password": "password123", "role": UserRole.CUSTOMER},
        {"name": "Gate Manager East", "email": "entry@event.com", "password": "password123", "role": UserRole.ENTRY_MANAGER},
        {"name": "Support Lead", "email": "support@event.com", "password": "password123", "role": UserRole.SUPPORT},
    ]

    for u in users:
        db_user = db.query(User).filter(User.email == u["email"]).first()
        if not db_user:
            new_user = User(
                name=u["name"],
                email=u["email"],
                password=get_password_hash(u["password"]),
                role=u["role"].value
            )
            db.add(new_user)
    db.commit()

    print("Seeding Venues...")
    venues_data = [
        {"name": "Madison Square Garden", "city": "New York", "address": "4 Pennsylvania Plaza", "total_capacity": 20000},
        {"name": "O2 Arena", "city": "London", "address": "Peninsula Square", "total_capacity": 15000},
        {"name": "Red Rocks Amphitheatre", "city": "Denver", "address": "18300 W Alameda Pkwy", "total_capacity": 9000},
        {"name": "Royal Albert Hall", "city": "London", "address": "Kensington Gore", "total_capacity": 5000},
    ]
    
    venues = []
    for v in venues_data:
        db_v = db.query(Venue).filter(Venue.name == v["name"]).first()
        if not db_v:
            db_v = Venue(**v)
            db.add(db_v)
            db.flush()
        venues.append(db_v)
    db.commit()

    print("Seeding Events...")
    events_data = [
        {
            "name": "Coldplay: Music of the Spheres",
            "category": "Concert",
            "event_date": datetime.datetime.now() + datetime.timedelta(days=30),
            "ticket_price": 120.0,
            "max_tickets_per_user": 4,
            "status": EventStatus.UPCOMING,
            "venue_id": venues[1].id
        },
        {
            "name": "Tech Innovators Summit 2026",
            "category": "Conference",
            "event_date": datetime.datetime.now() + datetime.timedelta(days=60),
            "ticket_price": 500.0,
            "max_tickets_per_user": 2,
            "status": EventStatus.UPCOMING,
            "venue_id": venues[0].id
        },
        {
            "name": "The Phantom of the Opera",
            "category": "Theatre",
            "event_date": datetime.datetime.now() + datetime.timedelta(days=15),
            "ticket_price": 85.0,
            "max_tickets_per_user": 6,
            "status": EventStatus.UPCOMING,
            "venue_id": venues[3].id
        },
        {
            "name": "Past Jazz Night",
            "category": "Music",
            "event_date": datetime.datetime.now() - datetime.timedelta(days=5),
            "ticket_price": 40.0,
            "max_tickets_per_user": 10,
            "status": EventStatus.CLOSED,
            "venue_id": venues[2].id
        }
    ]

    events = []
    for e in events_data:
        db_e = db.query(Event).filter(Event.name == e["name"]).first()
        if not db_e:
            db_e = Event(**e)
            db.add(db_e)
            db.flush()
            
            # Generate some seats for each new event
            print(f"Generating seats for {e['name']}...")
            for i in range(1, 21): # Seed 20 seats for demo
                seat = Seat(event_id=db_e.id, seat_number=f"Row-A-{i}", status=SeatStatus.AVAILABLE)
                db.add(seat)
        events.append(db_e)
    db.commit()

    print("Seeding Support Cases...")
    customer = db.query(User).filter(User.role == UserRole.CUSTOMER.value).first()
    if customer:
        cases = [
            {"user_id": customer.id, "subject": "Payment Failed", "description": "My payment was deducted twice.", "status": SupportStatus.OPEN},
            {"user_id": customer.id, "subject": "Seat Selection Issue", "description": "Cannot select corner seats.", "status": SupportStatus.IN_PROGRESS},
        ]
        for c in cases:
            existing = db.query(SupportCase).filter(SupportCase.subject == c["subject"]).first()
            if not existing:
                db.add(SupportCase(**c))
    
    db.commit()
    db.close()
    print("Seeding completed successfully!")

if __name__ == "__main__":
    seed_data()
