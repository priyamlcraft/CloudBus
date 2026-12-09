
from app import app
from extensions import db
from models import User


def promote_user_to_admin():

    print("\n===== CloudBus Admin Setup =====")

    email = input("Enter registered user email: ").strip().lower()

    if not email:
        print("Email is required.")
        return

    with app.app_context():

        user = User.query.filter_by(email=email).first()

        if not user:
            print("User not found. Please register first.")
            return

        if user.is_admin:
            print("This user is already an Admin.")
            return

        print(f"\nUser found: {user.name}")
        print(f"Email: {user.email}")

        confirmation = input(
            "\nType MAKE ADMIN to confirm: "
        ).strip()

        if confirmation != "MAKE ADMIN":
            print("Admin setup cancelled.")
            return

        try:
            user.is_admin = True
            db.session.commit()

            print("\nAdmin access granted successfully!")

        except Exception as error:
            db.session.rollback()
            print("Admin setup failed:", error)


if __name__ == "__main__":
    promote_user_to_admin()
