
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import select

from extensions import db
from models import Trip, Bus, BusRoute
from routes.admin import admin_required


admin_trips_bp = Blueprint(
    "admin_trips",
    __name__,
    url_prefix="/admin/trips"
)


@admin_trips_bp.route("/", methods=["GET", "POST"])
@admin_required
def manage_trips():

    if request.method == "POST":

        bus_id = request.form.get("bus_id", "").strip()
        route_id = request.form.get("route_id", "").strip()
        journey_date = request.form.get("journey_date", "").strip()
        departure_time = request.form.get("departure_time", "").strip()
        arrival_time = request.form.get("arrival_time", "").strip()
        fare = request.form.get("fare_per_seat", "").strip()

        if not all([
            bus_id, route_id, journey_date,
            departure_time, arrival_time, fare
        ]):
            flash("All fields are required.", "danger")
            return redirect(url_for("admin_trips.manage_trips"))

        try:
            bus_id = int(bus_id)
            route_id = int(route_id)

            selected_date = date.fromisoformat(journey_date)

            if selected_date <= date.today():
                raise ValueError

            selected_fare = Decimal(fare)

            if not selected_fare.is_finite() or selected_fare <= 0:
                raise ValueError

            if selected_fare > Decimal("999999.99"):
                raise ValueError

            datetime.strptime(departure_time, "%H:%M")
            datetime.strptime(arrival_time, "%H:%M")

            if arrival_time <= departure_time:
                raise ValueError

        except (ValueError, InvalidOperation):
            flash("Please enter valid journey details.", "danger")
            return redirect(url_for("admin_trips.manage_trips"))

        bus = db.session.get(Bus, bus_id)
        route = db.session.get(BusRoute, route_id)

        if not bus or not bus.is_active:
            flash("Please select an active bus.", "danger")
            return redirect(url_for("admin_trips.manage_trips"))

        if not route:
            flash("Please select a valid route.", "danger")
            return redirect(url_for("admin_trips.manage_trips"))

        try:
            new_trip = Trip(
                bus_id=bus.id,
                route_id=route.id,
                journey_date=selected_date,
                departure_time=departure_time,
                arrival_time=arrival_time,
                fare_per_seat=selected_fare,
                is_active=True
            )

            db.session.add(new_trip)
            db.session.commit()

            flash("Trip scheduled successfully!", "success")

        except Exception:
            db.session.rollback()
            flash("Unable to schedule trip. Please try again.", "danger")

        return redirect(url_for("admin_trips.manage_trips"))

    buses = db.session.scalars(
        select(Bus)
        .where(Bus.is_active.is_(True))
        .order_by(Bus.bus_name)
    ).all()

    routes = db.session.scalars(
        select(BusRoute)
        .order_by(BusRoute.source)
    ).all()

    trips = db.session.scalars(
        select(Trip)
        .order_by(Trip.journey_date.desc(), Trip.id.desc())
    ).all()

    return render_template(
        "admin/trips.html",
        buses=buses,
        routes=routes,
        trips=trips,
        today=date.today().isoformat()
    )
