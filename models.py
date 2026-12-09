
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship(
        "Booking",
        back_populates="user",
        lazy=True
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.email}>"


class BusRoute(db.Model):
    __tablename__ = "bus_routes"

    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(100), nullable=False)
    destination = db.Column(db.String(100), nullable=False)
    distance_km = db.Column(db.Float, nullable=True)

    trips = db.relationship(
        "Trip",
        back_populates="route",
        lazy=True
    )

    def __repr__(self):
        return f"<Route {self.source} to {self.destination}>"


class Bus(db.Model):
    __tablename__ = "buses"

    id = db.Column(db.Integer, primary_key=True)
    bus_number = db.Column(db.String(30), unique=True, nullable=False)
    bus_name = db.Column(db.String(100), nullable=False)
    bus_type = db.Column(db.String(50), default="AC")
    total_seats = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    trips = db.relationship(
        "Trip",
        back_populates="bus",
        lazy=True
    )

    def __repr__(self):
        return f"<Bus {self.bus_number}>"


class Trip(db.Model):
    __tablename__ = "trips"

    id = db.Column(db.Integer, primary_key=True)

    bus_id = db.Column(
        db.Integer,
        db.ForeignKey("buses.id"),
        nullable=False
    )

    route_id = db.Column(
        db.Integer,
        db.ForeignKey("bus_routes.id"),
        nullable=False
    )

    journey_date = db.Column(db.Date, nullable=False)
    departure_time = db.Column(db.String(20), nullable=False)
    arrival_time = db.Column(db.String(20), nullable=False)

    fare_per_seat = db.Column(db.Numeric(10, 2), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    bus = db.relationship("Bus", back_populates="trips")
    route = db.relationship("BusRoute", back_populates="trips")

    bookings = db.relationship(
        "Booking",
        back_populates="trip",
        lazy=True
    )

    booked_seats = db.relationship(
        "BookingSeat",
        back_populates="trip",
        lazy=True
    )

    def __repr__(self):
        return f"<Trip {self.id}>"


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)

    booking_reference = db.Column(
        db.String(40),
        unique=True,
        nullable=False,
        index=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    trip_id = db.Column(
        db.Integer,
        db.ForeignKey("trips.id"),
        nullable=False
    )

    total_fare = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(
        db.String(20),
        default="CONFIRMED",
        nullable=False
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="bookings")
    trip = db.relationship("Trip", back_populates="bookings")

    seats = db.relationship(
        "BookingSeat",
        back_populates="booking",
        cascade="all, delete-orphan",
        lazy=True
    )

    def __repr__(self):
        return f"<Booking {self.booking_reference}>"


class BookingSeat(db.Model):
    __tablename__ = "booking_seats"

    id = db.Column(db.Integer, primary_key=True)

    booking_id = db.Column(
        db.Integer,
        db.ForeignKey("bookings.id"),
        nullable=False
    )

    trip_id = db.Column(
        db.Integer,
        db.ForeignKey("trips.id"),
        nullable=False
    )

    seat_number = db.Column(db.String(10), nullable=False)

    booking = db.relationship("Booking", back_populates="seats")
    trip = db.relationship("Trip", back_populates="booked_seats")

    __table_args__ = (
        db.UniqueConstraint(
            "trip_id",
            "seat_number",
            name="unique_trip_seat"
        ),
    )

    def __repr__(self):
        return f"<Seat {self.seat_number}>"
