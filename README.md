# 🏥 Rural Health Access App

A full-stack Flask web application designed to bridge the healthcare gap in rural India. Helps users find nearby doctors, book appointments, and access health services — even with limited internet connectivity.

---

## 📸 Screenshots (PDF)

[View Screenshots](https://drive.google.com/file/d/1Gp97A4Ym0E0qGDTACUeMYDOsrI_6j2I3/view?usp=sharing)

---

## 🌟 Features

### 👤 User Authentication
- Register & Login with secure password hashing (Werkzeug)
- Session-based authentication
- Admin & patient role separation

### 🩺 Doctor Listing
- Browse all doctors with specialization, location, availability, and fee
- Search by name or specialization
- Filter by location and specialization
- Doctor profile detail pages

### 📅 Appointment Booking
- Select doctor → choose date → pick time slot
- Conflict detection (no double-bookings)
- Notes/symptoms field
- Live booking summary before confirmation

### 📊 User Dashboard
- View upcoming, completed, and cancelled appointments
- Cancel or reschedule appointments
- Auto-marks past appointments as "completed"

### 📴 Offline-Friendly
- Doctors list cached in `localStorage` via `/api/doctors`
- Offline banner shown when network lost
- Last-viewed doctors accessible without internet

### 🛠 Admin Panel
- Add, edit, delete doctors
- View all appointments across the system
- Dashboard with live stats

---

## 🧱 Tech Stack

| Layer     | Technology              |
|-----------|------------------------|
| Backend   | Python 3.x + Flask     |
| Database  | SQLite (via sqlite3)   |
| Frontend  | Bootstrap 5, HTML5, CSS3 |
| Offline   | localStorage + Fetch API |

---

## 📂 Project Structure

```
rural_health_app/
├── app.py              # Flask app
├── health.db           # SQLite DB
├── requirements.txt
├── README.md
│
├── templates/          # HTML pages (UI views: home, auth, doctors, booking, dashboard, admin)
│
└── static/             # Assets (CSS, JS)
    ├── css/style.css
    └── js/app.js
    
```

---

## ⚙️ Setup & Installation

### 1. Clone or download the project

```bash
cd rural_health_app
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

### 5. Open in browser

```
http://localhost:5000
```

---

## 🔐 Demo Credentials

| Role  | Email               | Password   |
|-------|---------------------|------------|
| Admin | admin@health.com    | admin123   |
| User  | Register a new account |         |


---

## 📦 requirements.txt

```
Flask>=2.3.0
Werkzeug>=2.3.0
```

---

## 🚀 Future Enhancements

- SMS appointment reminders (Twilio)
- Real GPS-based location detection
- Telemedicine video call integration
- Multi-language support (Hindi, Telugu)
- PWA (Progressive Web App) for full offline support
- Doctor rating & review system

---

## 🇮🇳 Built for Rural India

This app is designed with rural users in mind:
- Works on slow 2G/3G connections
- Lightweight pages with minimal JS
- Offline caching ensures doctors are visible without internet
- Simple, clean UI that works on low-end mobile devices

---

*Made with ❤️ for rural communities across Bharat*