
from flask import Flask, render_template, redirect, url_for, flash
from flask_login import current_user

from config import Config
from extensions import db, login_manager, csrf


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    from models import User
    from routes.auth import auth_bp
    from routes.bus import bus_bp
    from routes.booking import booking_bp
    from routes.admin import admin_bp
    from routes.admin_routes import admin_routes_bp
    from routes.admin_buses import admin_buses_bp
    from routes.admin_trips import admin_trips_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(bus_bp)
    app.register_blueprint(booking_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(admin_routes_bp)
    app.register_blueprint(admin_buses_bp)
    app.register_blueprint(admin_trips_bp)

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/dashboard")
    def dashboard():
        if not current_user.is_authenticated:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return render_template("dashboard.html")

    @app.route("/health")
    def health():
        return {"status": "healthy", "application": "CloudBus"}, 200

    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
