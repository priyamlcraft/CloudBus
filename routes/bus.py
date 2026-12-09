
from datetime import date

from flask import Blueprint, render_template, request
from flask_login import login_required
from sqlalchemy import select, func

from extensions import db
from models import Trip, Bus, BusRoute

bus_bp = Blueprint("bus", __name__)


@bus_bp.route("/search-buses", methods=["GET", "POST"])
@login_required
def search_buses():

    trips = []

    if request.method == "POST":

        source = request.form.get("source", "").strip()
        destination = request.form.get("destination", "").strip()
        journey_date = request.form.get("journey_date", "").strip()

        # Debug submitted form data
        print("DEBUG SOURCE:", repr(source))
        print("DEBUG DESTINATION:", repr(destination))
        print("DEBUG DATE:", repr(journey_date))

        if source and destination and journey_date:

            try:
                selected_date = date.fromisoformat(journey_date)

                if selected_date >= date.today():

                    statement = (
                        select(Trip)
                        .join(Bus, Trip.bus_id == Bus.id)
                        .join(BusRoute, Trip.route_id == BusRoute.id)
                        .where(
                            func.lower(func.trim(BusRoute.source))
                            == source.lower(),

                            func.lower(func.trim(BusRoute.destination))
                            == destination.lower(),

                            Trip.journey_date == selected_date,
                            Trip.is_active.is_(True),
                            Bus.is_active.is_(True)
                        )
                        .order_by(Trip.departure_time.asc())
                    )

                    trips = db.session.scalars(statement).all()

                    # Debug search results
                    print("DEBUG SEARCH RESULTS:", len(trips))

                else:
                    print("DEBUG: Journey date is in the past.")

            except ValueError:
                print("DEBUG: Invalid journey date.")
                trips = []

        else:
            print("DEBUG: One or more search fields are empty.")

    return render_template(
        "search_buses.html",
        trips=trips,
        today=date.today().isoformat()
    )
