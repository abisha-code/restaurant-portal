# Bella Vista — Restaurant Customer Management Portal

A full-stack restaurant website built with Flask and PostgreSQL. Bella Vista lets visitors reserve tables, send inquiries, or sign up for membership — all captured into a unified customer database, with a REST API and an admin dashboard for tracking customer activity in real time.

## Features

- 🍽️ Public-facing restaurant website (Home, Menu, Reservations)
- 📋 Combined form for table reservations, general inquiries, and membership sign-ups
- 🗄️ Customer data stored in PostgreSQL using SQLAlchemy ORM
- 🔌 REST API endpoints for accessing and creating customer records (JSON)
- 📊 Admin dashboard with live stats and inquiry status tracking (Yet to Start / In Progress / Resolved)
- ✅ Server-side validation (duplicate email handling, booking hours, guest limits)

## Tech Stack

- **Backend:** Python, Flask
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy (Flask-SQLAlchemy)
- **Frontend:** HTML5, CSS3, JavaScript, Jinja2

## Project Structure

```
restaurant-portal/
├── app.py                 # Flask app & routes
├── models.py               # SQLAlchemy ORM models
├── config.py                # Database configuration
├── extensions.py             # SQLAlchemy instance
├── templates/                 # HTML pages
│   ├── home.html
│   ├── menu.html
│   ├── reserve.html
│   ├── thank_you.html
│   └── admin.html
├── static/
│   └── css/
│       └── style.css
├── requirements.txt
└── .env                        # Environment variables (not committed)
```

## Database Schema

**customers**
| Column | Type | Notes |
|--------|------|-------|
| id | Integer | Primary key |
| name | String(100) | Required |
| email | String(100) | Required, unique |
| phone | String(20) | |
| source | String(20) | reservation / contact / signup |
| message | Text | Inquiry subject & message, if applicable |
| status | String(20) | yet_to_start / in_progress / resolved |
| created_at | DateTime | Auto timestamp |

**reservations**
| Column | Type | Notes |
|--------|------|-------|
| id | Integer | Primary key |
| customer_id | Integer | Foreign key → customers.id |
| date | Date | |
| time | Time | |
| guests | Integer | |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|--------------|
| GET | `/api/customers` | Get all customers |
| GET | `/api/customers/<id>` | Get a single customer |
| POST | `/api/customers` | Create a new customer |
| GET | `/api/reservations` | Get all reservations |

## Setup

1. **Clone the repository**
```bash
git clone https://github.com/your-username/bella-vista-restaurant-portal.git
cd restaurant-portal
```

2. **Create and activate a virtual environment**
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate    # Mac/Linux
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up PostgreSQL**

Create a database named `restaurant_db` (via pgAdmin or `psql`).

5. **Create a `.env` file** in the project root with:
```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/restaurant_db
SECRET_KEY=your_secret_key
```

6. **Run the app**
```bash
python app.py
```

7. Visit `http://127.0.0.1:5000`

## Pages

| Route | Description |
|-------|--------------|
| `/` | Home page |
| `/menu` | Restaurant menu |
| `/reserve` | Reservation / Inquiry / Sign-up form |
| `/admin` | Admin dashboard — customer & inquiry overview |

## Future Improvements

- Admin authentication
- Double-booking prevention for reservations
- Pagination for large customer lists
- Email notifications on reservation confirmation

## License

This project was built for educational/portfolio purposes.
