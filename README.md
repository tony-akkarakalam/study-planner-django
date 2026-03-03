# Personal Study Planner & Productivity Dashboard

A complete Django full-stack productivity platform with planner workflows, analytics dashboards, and polished responsive UI.

Created by Antony Joe.

## Stack
- Backend: Django
- Database: SQLite (dev), PostgreSQL (production)
- Frontend: Bootstrap 5 + custom CSS/JS
- Charts: Chart.js
- Static handling: WhiteNoise
- WSGI: Gunicorn
- Config: python-dotenv

## Features
- Authentication: register, login, logout, profile, password change
- Subjects CRUD
- Study Sessions CRUD with auto duration
- Tasks CRUD with priority/status filters
- Daily goals and progress tracking
- Study streak calculation
- Calendar view
- Dashboard analytics:
  - Total study hours
  - Weekly line chart
  - Monthly productivity chart
  - Subject-wise pie chart
  - Completion percentage
  - Daily goal progress
  - Study streak
  - Pending tasks
- Pomodoro timer
- Dark/Light mode toggle
- AJAX status toggles
- Toast notifications
- PDF report export
- Optional email reminders via management command (`python manage.py send_reminders`)
- Custom 404/500 pages

## Local Setup
1. Create virtual environment and activate it.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Apply migrations:
   ```bash
   python manage.py migrate
   ```
4. Run server:
   ```bash
   python manage.py runserver
   ```
5. Create admin user (optional):
   ```bash
   python manage.py createsuperuser
   ```

## Testing
Run validation suite:
```bash
python manage.py test accounts planner dashboard -v 2
python manage.py check
python manage.py makemigrations --check --dry-run
```

## Environment Variables
Use `.env` file:
- `DJANGO_SETTINGS_MODULE=studyplanner.settings.development`
- `DJANGO_SECRET_KEY=...`
- `DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost`
- PostgreSQL vars for production:
  - `POSTGRES_DB`
  - `POSTGRES_USER`
  - `POSTGRES_PASSWORD`
  - `POSTGRES_HOST`
  - `POSTGRES_PORT`

## Deployment (Render/Railway)
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn studyplanner.wsgi`
- Set env: `DJANGO_SETTINGS_MODULE=studyplanner.settings.production`
- Configure PostgreSQL environment variables.
- Run reminder command on a schedule (optional): `python manage.py send_reminders`

## Notes
- Production settings enable WhiteNoise and secure cookie flags.
- In production, make sure `DJANGO_SECRET_KEY` is strong and unique.
