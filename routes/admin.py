
from functools import wraps

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(view_function):
    @wraps(view_function)
    @login_required
    def decorated_function(*args, **kwargs):

        if not current_user.is_admin:
            flash(
                "Access denied. Admin permission required.",
                "danger"
            )
            return redirect(url_for("dashboard"))

        return view_function(*args, **kwargs)

    return decorated_function


@admin_bp.route("/")
@admin_required
def dashboard():

    return render_template("admin/dashboard.html")
