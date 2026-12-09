
from datetime import date
from decimal import Decimal
from uuid import uuid4

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)
from flask_login import login_required, current_user
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import Trip, Booking, BookingSeat
from utils.qr import generate_qr_code


booking_bp = Blueprint("booking", __name__)


@booking_bp.route("/trip/<int:trip_id>/seats")
@login_required
def select_seats(trip_id):

    trip = db.session.get(Trip, trip_id)

    if not trip or not trip.is_active or not trip.bus.is_active:
        flash("This bus trip is not available.", "warning")
        return redirect(url_for("bus.search_buses"))

    if trip.journey_date < date.today():
        flash("This journey date has already passed.", "warning")
        return redirect(url_for("bus.search_buses"))

    booked_seats = db.session.scalars(
        select(BookingSeat.seat_number).where(
            BookingSeat.trip_id == trip.id
        )
    ).all()

    all_seats = [
        str(number)
        for number in range(1, trip.bus.total_seats + 1)
    ]

    available_seats = [
        seat for seat in all_seats
        if seat not in booked_seats
    ]

    return render_template(
        "select_seats.html",
        trip=trip,
        all_seats=all_seats,
        booked_seats=booked_seats,
        available_seats=available_seats
    )


@booking_bp.route("/trip/<int:trip_id>/book", methods=["POST"])
@login_required
def create_booking(trip_id):

    trip = db.session.get(Trip, trip_id)

    if not trip or not trip.is_active or not trip.bus.is_active:
        flash("This bus trip is not available.", "warning")
        return redirect(url_for("bus.search_buses"))

    if trip.journey_date < date.today():
        flash("This journey date has already passed.", "warning")
        return redirect(url_for("bus.search_buses"))

    selected_seats = request.form.getlist("seats")
    selected_seats = list(dict.fromkeys(selected_seats))

    if not selected_seats:
        flash("Please select at least one seat.", "warning")
        return redirect(url_for("booking.select_seats", trip_id=trip.id))

    valid_seats = {
        str(number)
        for number in range(1, trip.bus.total_seats + 1)
    }

    if not set(selected_seats).issubset(valid_seats):
        flash("Invalid seat selection.", "danger")
        return redirect(url_for("booking.select_seats", trip_id=trip.id))

    already_booked = db.session.scalars(
        select(BookingSeat.seat_number).where(
            BookingSeat.trip_id == trip.id,
            BookingSeat.seat_number.in_(selected_seats)
        )
    ).all()

    if already_booked:
        flash(
            "Some selected seats are already booked. Please select again.",
            "warning"
        )
        return redirect(url_for("booking.select_seats", trip_id=trip.id))

    total_fare = Decimal(str(trip.fare_per_seat)) * len(selected_seats)

    booking = Booking(
        booking_reference="CB-" + uuid4().hex[:12].upper(),
        user_id=current_user.id,
        trip_id=trip.id,
        total_fare=total_fare,
        status="CONFIRMED"
    )

    try:
        db.session.add(booking)
        db.session.flush()

        for seat_number in selected_seats:
            db.session.add(
                BookingSeat(
                    booking_id=booking.id,
                    trip_id=trip.id,
                    seat_number=seat_number
                )
            )

        db.session.commit()

        flash("Your booking has been confirmed!", "success")

        return redirect(
            url_for(
                "booking.booking_detail",
                reference=booking.booking_reference
            )
        )

    except IntegrityError:
        db.session.rollback()
        flash(
            "A selected seat was just booked by another user. Please try again.",
            "warning"
        )

    except Exception:
        db.session.rollback()
        flash("Booking failed. Please try again.", "danger")

    return redirect(url_for("booking.select_seats", trip_id=trip.id))


@booking_bp.route("/my-bookings")
@login_required
def my_bookings():

    bookings = db.session.scalars(
        select(Booking)
        .where(Booking.user_id == current_user.id)
        .order_by(Booking.created_at.desc())
    ).all()

    return render_template(
        "my_bookings.html",
        bookings=bookings
    )


@booking_bp.route("/booking/<string:reference>")
@login_required
def booking_detail(reference):

    booking = db.session.scalar(
        select(Booking).where(
            Booking.booking_reference == reference,
            Booking.user_id == current_user.id
        )
    )

    if not booking:
        flash("Booking not found or access denied.", "danger")
        return redirect(url_for("booking.my_bookings"))

    verification_url = url_for(
        "booking.verify_ticket",
        reference=booking.booking_reference,
        _external=True
    )

    qr_code = generate_qr_code(verification_url)

    return render_template(
        "booking_detail.html",
        booking=booking,
        qr_code=qr_code
    )


@booking_bp.route("/verify-ticket-search", methods=["GET"])
def verify_ticket_search():

    reference = request.args.get("reference", "").strip()

    if not reference:
        flash("Please enter a booking reference.", "warning")
        return redirect(url_for("dashboard"))

    return redirect(
        url_for(
            "booking.verify_ticket",
            reference=reference
        )
    )


@booking_bp.route("/verify-ticket/<string:reference>")
def verify_ticket(reference):

    booking = db.session.scalar(
        select(Booking).where(
            Booking.booking_reference == reference
        )
    )

    if not booking:
        return render_template(
            "verify_ticket.html",
            booking=None
        ), 404

    return render_template(
        "verify_ticket.html",
        booking=booking
    )
