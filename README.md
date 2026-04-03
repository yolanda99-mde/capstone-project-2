# News Application – Capstone Consolidation

A Django news application where journalists write articles, editors approve them,
and readers subscribe to publishers and journalists. Built as part of the HyperionDev
Django Capstone series.

---

## Project Structure

```
news_consolidation/
├── .gitignore
├── Dockerfile
├── README.md
├── capstone.txt                    ← GitHub repo link
├── docs/
│   ├── conf.py                     ← Sphinx configuration
│   ├── index.rst
│   ├── modules.rst
│   └── _build/html/                ← Generated docs (open index.html in browser)
└── news_project/
    ├── manage.py
    ├── requirements.txt
    ├── news_app/                   ← Main application
    ├── users/                      ← Custom user model
    └── news_project/               ← Django project settings
```

---

## 1) Run with a Virtual Environment (venv)

### Windows (PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r news_project/requirements.txt
cd news_project
python manage.py migrate
python manage.py runserver
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r news_project/requirements.txt
cd news_project
python manage.py migrate
python manage.py runserver
```

Open: http://127.0.0.1:8000/

---

## 2) Run with Docker

### Build the image
```bash
docker build -t news-app .
```

### Run the container (SQLite, no setup needed)
```bash
docker run -p 8000:8000 news-app
```

### Run with MariaDB (using environment variables)
```bash
docker run -p 8000:8000 \
  -e DB_NAME=news_db \
  -e DB_USER=news_user \
  -e DB_PASSWORD=news_password \
  -e DB_HOST=host.docker.internal \
  news-app
```

Open: http://127.0.0.1:8000/

---

## 3) Environment Variables / Secrets

> **Do NOT commit secrets to public repos.** The `.gitignore` already excludes `.env`.

Create a `.env` file in the project root with:

```
DJANGO_SECRET_KEY=your-secret-key-here
DB_NAME=news_db
DB_USER=news_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=3306
```

For Gmail email notifications, open `news_project/news_project/settings.py` and update:
```python
EMAIL_HOST_USER = "your_gmail_address@gmail.com"
EMAIL_HOST_PASSWORD = "your_16_char_app_password"
```
Generate a Gmail App Password at: Google Account → Security → 2-Step Verification → App Passwords.

---

## 4) Database Setup (MariaDB)

```sql
CREATE DATABASE news_db;
CREATE USER 'news_user'@'localhost' IDENTIFIED BY 'news_password';
GRANT ALL PRIVILEGES ON news_db.* TO 'news_user'@'localhost';
FLUSH PRIVILEGES;
```

Then run:
```bash
python manage.py migrate
```

---

## 5) Running Tests

```bash
cd news_project
python manage.py test news_app
```

The test suite covers 18 tests across 4 test classes:
API article filtering, newsletter filtering, editor approval workflow, and user role assignment.

---

## 6) Sphinx Documentation

Pre-generated documentation is in `docs/_build/html/index.html` — open it in your browser.

To regenerate after adding docstrings:
```bash
pip install sphinx sphinx-rtd-theme
cd docs
sphinx-build -b html . _build/html
```

---

## 7) Git Branching Strategy

This project follows the required branching workflow:

- `main` — stable production branch
- `docs` — Sphinx docstrings and documentation added here
- `container` — Dockerfile added here

Both `docs` and `container` were merged into `main`.

---

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/articles/` | Approved articles (filtered by subscriptions if authenticated) |
| GET | `/api/newsletters/` | Newsletters (filtered by subscriptions if authenticated) |
| GET | `/articles/` | Editor article review dashboard |
| GET/POST | `/` | Journalist article creation form |
| POST | `/approve/<id>/` | Editor article approval |
