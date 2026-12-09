
from datetime import date, timedelta
from decimal import Decimal

from app import app
from extensions import db
from models import Bus, BusRoute, Trip


def seed_database():
    with app.app_context():

        route = db.session.execute(
            db.select(BusRoute).where(
                BusRoute.source == "Bankura",
                BusRoute.destination == "Kolkata"
            )
        ).scalar_one_or_none()

        if route is None:
            route = BusRoute(
                source="Bankura",
                destination="Kolkata",
                distance_km=230
            )
            db.session.add(route)
            db.session.flush()

        bus = db.session.execute(
            db.select(Bus).where(
                Bus.bus_number == "WB39A1001"
            )
        ).scalar_one_or_none()

        if bus is None:
            bus = Bus(
                bus_number="WB39A1001",
                bus_name="CloudBus Express",
                bus_type="AC",
                total_seats=40
            )
            db.session.add(bus)
            db.session.flush()

        journey_date = date.today() + timedelta(days=1)

        existing_trip = db.session.execute(
            db.select(Trip).where(
                Trip.bus_id == bus.id,
                Trip.route_id == route.id,
                Trip.journey_date == journey_date
            )
        ).scalar_one_or_none()

        if existing_trip is None:
            trip = Trip(
                bus_id=bus.id,
                route_id=route.id,
                journey_date=journey_date,
                departure_time="08:00 AM",
                arrival_time="01:00 PM",
                fare_per_seat=Decimal("450.00")
            )
            db.session.add(trip)

        db.session.commit()

        print("Sample CloudBus data added successfully!")
        print("Route: Bankura to Kolkata")
        print("Journey date:", journey_date)


if __name__ == "__main__":
    seed_database()
