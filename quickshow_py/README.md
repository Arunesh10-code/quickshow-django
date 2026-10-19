# QuickShow - Movie Ticket Booking (Python / Django)

Features
- Signup, login, logout (Django auth). Superuser = admin
- Movies with search and genre filter, movie page with show timings
- Seat map (rows A-H, 10 seats each, max 5 per booking)
- Seats are held for 10 minutes. Unpaid bookings expire and seats are freed automatically
- A database unique constraint (show + seat) stops double booking
- Demo payment page, My bookings with countdown
- Admin dashboard (revenue and stats) + Django admin to add movies, shows and manage bookings

## Run it (Python 3.10+)
```
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python manage.py makemigrations tickets
python manage.py migrate
python manage.py seed          # admin user + 6 sample movies with shows
python manage.py runserver
```
Open http://127.0.0.1:8000

Admin login: `admin` / `admin123` -> use Dashboard and Manage data in the top bar.

## Project map
- `tickets/models.py`   Movie, Show, Booking, BookedSeat
- `tickets/views.py`    all pages and booking logic
- `tickets/admin.py`    admin panel setup
- `templates/`          HTML pages, `static/` CSS and JS
