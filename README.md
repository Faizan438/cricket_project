# Cricket League & Tournament Management (Flask)

A Flask + SQLAlchemy web app for running a cricket league: teams, players, tournaments, matches,
ball-by-ball scoring, tickets, sponsors and more.

- **40 related tables** in `models.py` (every `*_id` foreign key gets a SQLAlchemy relationship)
- **Full CRUD** on all 40 tables (`crud.py`), with required-field and server-side validation, flash messages and Post-Redirect-Get
- **Sessions**: login/logout; login is required to view the dashboard or manage records. CSRF token on every POST
- **Jinja2 inheritance**: every page extends `Templates/base.html`

## Setup
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed.py                  # creates cricket.db with sample data
python app.py                   # open http://127.0.0.1:5000
```
Admin login after seeding: `admin` / `admin123`.

Environment variables (optional): `SECRET_KEY` (set a real one outside development), `DATABASE_URL`.

## Deploy on Render

1. Connect the GitHub repository to a new Render **Web Service** using the Python runtime.
2. Set the build command to `pip install -r requirements.txt` and the start command to
   `gunicorn --bind 0.0.0.0:$PORT wsgi:app`.
3. Create a Render Postgres database in the same region as the web service. Set the web service's
   `DATABASE_URL` to the database's internal connection URL and set `SECRET_KEY` to a strong,
   unique secret. Render's database URL is converted to the Psycopg SQLAlchemy dialect by `app.py`.
4. For the first deploy only, set `INITIAL_ADMIN_USERNAME` and `INITIAL_ADMIN_PASSWORD` as secret
   environment variables. Use a password with at least 12 characters. The app creates this account
   if it doesn't already exist; remove both variables after the first successful deploy.
5. Deploy the service. It will create the database tables automatically.

Do not run `seed.py` against the production database: it drops all tables before loading sample
data. Render's local filesystem is not persistent, so use Postgres rather than the default SQLite
database for deployment. On Render's Free plan, Shell access isn't available, so use the one-time
admin bootstrap environment variables instead.

## Structure
`app.py` app factory + login/logout · `wsgi.py` production entry point · `models.py` tables ·
`crud.py` routes (blueprint) · `seed.py` sample data · `Templates/` · `Static/style.css`
