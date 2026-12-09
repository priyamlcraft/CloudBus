# 🚌 CloudBus – Cloud-Based Bus Pass & Ticket Booking System

A web-based bus ticket booking platform designed to make bus reservations easier, safer, and more reliable through cloud technology.

## 📌 Project Overview

**CloudBus** is a cloud-based bus ticket booking system developed using Python Flask. It allows users to search for buses, view available trips, select seats, book tickets, and access booking details with QR-code verification.

The system also provides an administrative dashboard for managing routes, buses, trips, and bookings.

The project focuses on reducing ticket loss, preventing duplicate seat reservations, maintaining accurate ticket pricing, and improving booking reliability.

## ✨ Key Features

### 👤 User Features
- User registration and secure login.
- Search buses by source, destination, and travel date.
- View available buses and trip details.
- Select seats and book tickets online.
- View booking history and ticket details.
- QR-code-based ticket verification.
- Unique booking references for ticket identification.

### 🔐 Security & Reliability
- Login-based access control.
- CSRF protection for forms.
- Server-side fare validation.
- Duplicate seat booking prevention.
- Database-backed booking records.
- QR-based ticket verification.

### 🛠️ Admin Features
- Admin dashboard.
- Manage bus routes.
- Add and manage buses.
- Create and manage trips.
- Monitor booking information.

## 🧰 Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS |
| Database | SQLite / PostgreSQL |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Login |
| Security | Flask-WTF, CSRF |
| QR Generation | qrcode, Pillow |
| Deployment | Render |
| Production Server | Gunicorn |
| Version Control | Git, GitHub |

## 🏗️ Project Structure

```text
CloudBus/
│
├── app.py
├── config.py
├── extensions.py
├── models.py
├── seed.py
├── promote_admin.py
├── requirements.txt
├── README.md
│
├── routes/
│   ├── auth.py
│   ├── bus.py
│   ├── booking.py
│   ├── admin.py
│   ├── admin_routes.py
│   ├── admin_buses.py
│   └── admin_trips.py
│
├── services/
├── utils/
│   └── qr.py
│
├── templates/
├── static/
└── tests/
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/priyamlcraft/CloudBus.git
cd CloudBus
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///cloudbus.db
```

For production, configure a secure secret key and a persistent PostgreSQL database through the hosting provider's environment settings.

### 5. Run the Application

```bash
python app.py
```

Open in your browser:

```text
http://127.0.0.1:5000/
```

## ☁️ Cloud Deployment

The application is prepared for deployment on cloud hosting platforms such as Render.

**Production start command:**

```bash
gunicorn app:app
```

Cloud deployment requires appropriate environment variables and persistent database configuration.

## 📈 Scalability & Reliability Goals

CloudBus is designed with the following cloud-computing objectives:

- Support reliable online ticket booking.
- Maintain booking records in a database.
- Prevent duplicate seat reservations.
- Validate ticket fares on the server.
- Use a production-ready WSGI server.
- Support future horizontal scaling and dynamic server provisioning through cloud infrastructure.

*Note: Automatic server scaling depends on the hosting provider and selected service plan.*

## 🧪 Testing

The following application functions have been manually checked during development:

User registration and login.

Bus search.

Seat selection and booking.

Duplicate seat booking prevention.

QR-code generation and ticket verification.

Further testing under concurrent users and cloud deployment is required to evaluate production scalability.

🔮 Future Enhancements

Automatic cloud server provisioning and autoscaling.

Online payment gateway integration.

Email and SMS booking notifications.

Live bus tracking.

Digital bus passes.

Advanced booking analytics.

Improved monitoring and load testing.

🎯 Project Objective

To develop a reliable and scalable cloud-based bus booking platform that improves the traditional ticket reservation process through secure digital booking, accurate pricing, QR verification, and cloud infrastructure.

👩‍💻 Developer

Priya Mandal

B.Tech – Information Technology

GitHub: @priyamlcraft

⭐ If you find this project useful, consider giving the repository a star.

Project: CloudBus – Cloud-Based Bus Pass & Ticket Booking System
