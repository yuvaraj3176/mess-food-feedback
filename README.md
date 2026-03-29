# 🍽️ Mess Food Feedback System (College)

A web-based feedback system for college mess food quality tracking. Students can rate meals daily, view real-time analytics, and help improve food quality through structured feedback.

## 🎯 Problem Statement

Students frequently complain about food quality in college mess, but there is no structured system to collect, track, and act on this feedback.

## 💡 Solution

- Students rate food daily with 1-5 star ratings and comments
- Real-time dashboard shows live ratings and trends
- Automatic alerts when food rating drops below threshold
- Admin panel for mess menu management

## 🚀 Features

- **User Authentication** — Register and login with secure credentials
- **Food Rating** — Rate meals (1-5 stars) with optional comments
- **Real-time Dashboard** — Live charts and statistics using WebSocket
- **CRUD Operations** — Create, Read, Update, Delete feedback and menu items
- **Email Alerts** — Notifications when ratings drop (demo mode: console-logged)
- **Admin Panel** — Manage weekly mess menu
- **Responsive Design** — Works on desktop, tablet, and mobile

## 🔌 APIs Used

1. **Flask-SocketIO (WebSocket API)** — Real-time live rating updates
2. **Chart.js API** — Visual graphs (bar, line, pie charts)
3. **Flask-Mail (SMTP Email API)** — Email alerts for low ratings
4. **Custom REST API** — Backend CRUD endpoints for data
5. **Browser Notification API** — In-app alerts and toast notifications

## 🛠️ Tech Stack

| Component | Technology |
|:----------|:-----------|
| Backend | Python 3.14, Flask 3.x |
| Database | SQLite (SQLAlchemy ORM) |
| Real-time | Flask-SocketIO |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5 |
| Charts | Chart.js |
| Auth | Flask-Login |

## 📦 Setup Instructions

### 1. Clone the Repository
```bash
git clone <your-github-repo-url>
cd mess-feedback-system
```

### 2. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate    # Windows
# source venv/bin/activate  # macOS/Linux
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

### 5. Seed Sample Data (Optional)
```bash
python seed_data.py
```

### 6. Open in Browser
```
http://localhost:5000
```

## 👥 Team Members

| Member | Role | Branch |
|:-------|:-----|:-------|
| Member 1 | Project Lead — Core Backend & Foundation | `main` |
| Member 2 | Authentication System | `feature/authentication` |
| Member 3 | Feedback CRUD & Menu Management | `feature/feedback-menu` |
| Member 4 | Dashboard, APIs & Notifications | `feature/dashboard-api` |

## 📁 Project Structure

```
mess-feedback-system/
├── app.py                    # Main Flask application
├── config.py                 # App configuration
├── models.py                 # Database models
├── requirements.txt          # Python dependencies
├── seed_data.py              # Sample data seeder
├── README.md                 # Documentation
├── routes/
│   ├── auth.py               # Authentication routes
│   ├── feedback.py           # Feedback CRUD routes
│   ├── menu.py               # Menu management routes
│   ├── dashboard.py          # Dashboard routes
│   └── api.py                # REST API endpoints
├── templates/                # HTML templates
└── static/                   # CSS, JS, Images
```

## 📄 License

This project is created for educational purposes as part of a college project.
