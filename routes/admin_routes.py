
from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import select

from extensions import db
from models import BusRoute
from routes.admin import admin_required


admin_routes_bp = Blueprint(
    "admin_routes",
    __name__,
    url_prefix="/admin/routes"
)


@admin_routes_bp.route("/", methods=["GET", "POST"])
@admin_required
def manage_routes():

    if request.method == "POST":

        source = request.form.get("source", "").strip()
        destination = request.form.get("destination", "").strip()
        distance = request.form.get("distance_km", "").strip()

        if not source or not destination:
            flash("Source and destination are required.", "danger")
            return redirect(url_for("admin_routes.manage_routes"))

        if source.casefold() == destination.casefold():
            flash("Source and destination cannot be the same.", "danger")
            return redirect(url_for("admin_routes.manage_routes"))

        if len(source) > 100 or len(destination) > 100:
            flash("Location names must be within 100 characters.", "danger")
            return redirect(url_for("admin_routes.manage_routes"))

        existing_route = db.session.scalar(
            select(BusRoute).where(
                BusRoute.source.ilike(source),
                BusRoute.destination.ilike(destination)
            )
        )

        if existing_route:
            flash("This route already exists.", "warning")
            return redirect(url_for("admin_routes.manage_routes"))

        distance_value = None

        if distance:
            try:
                distance_value = float(distance)

                if distance_value <= 0:
                    raise ValueError

            except ValueError:
                flash("Enter a valid positive distance.", "danger")
                return redirect(url_for("admin_routes.manage_routes"))

        try:
            new_route = BusRoute(
                source=source,
                destination=destination,
                distance_km=distance_value
            )

            db.session.add(new_route)
            db.session.commit()

            flash("Route added successfully!", "success")

        except Exception:
            db.session.rollback()
            flash("Unable to add route. Please try again.", "danger")

        return redirect(url_for("admin_routes.manage_routes"))

    routes = db.session.scalars(
        select(BusRoute).order_by(BusRoute.id.desc())
    ).all()

    return render_template(
        "admin/routes.html",
        routes=routes
    )
