
from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import select

from extensions import db
from models import Bus
from routes.admin import admin_required


admin_buses_bp = Blueprint(
    "admin_buses",
    __name__,
    url_prefix="/admin/buses"
)


@admin_buses_bp.route("/", methods=["GET", "POST"])
@admin_required
def manage_buses():

    if request.method == "POST":

        bus_name = request.form.get("bus_name", "").strip()
        bus_number = request.form.get("bus_number", "").strip().upper()
        bus_type = request.form.get("bus_type", "").strip()
        total_seats = request.form.get("total_seats", "").strip()

        if not all([bus_name, bus_number, bus_type, total_seats]):
            flash("All fields are required.", "danger")
            return redirect(url_for("admin_buses.manage_buses"))

        if len(bus_name) > 100 or len(bus_number) > 30:
            flash("Bus name or number is too long.", "danger")
            return redirect(url_for("admin_buses.manage_buses"))

        if bus_type not in ["AC", "Non-AC"]:
            flash("Select a valid bus type.", "danger")
            return redirect(url_for("admin_buses.manage_buses"))

        try:
            seat_count = int(total_seats)

            if not 1 <= seat_count <= 100:
                raise ValueError

        except ValueError:
            flash("Seat capacity must be between 1 and 100.", "danger")
            return redirect(url_for("admin_buses.manage_buses"))

        existing_bus = db.session.scalar(
            select(Bus).where(
                Bus.bus_number == bus_number
            )
        )

        if existing_bus:
            flash("This bus number is already registered.", "warning")
            return redirect(url_for("admin_buses.manage_buses"))

        try:
            new_bus = Bus(
                bus_name=bus_name,
                bus_number=bus_number,
                bus_type=bus_type,
                total_seats=seat_count
            )

            db.session.add(new_bus)
            db.session.commit()

            flash("Bus added successfully!", "success")

        except Exception:
            db.session.rollback()
            flash("Unable to add bus. Please try again.", "danger")

        return redirect(url_for("admin_buses.manage_buses"))

    buses = db.session.scalars(
        select(Bus).order_by(Bus.id.desc())
    ).all()

    return render_template(
        "admin/buses.html",
        buses=buses
    )
