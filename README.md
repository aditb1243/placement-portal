## Campus Placements

Web app for managing campus recruitment - admin approves companies, companies post drives, students apply.

Flask + Vue.js + SQLite + Redis + Celery.

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker Desktop (for Redis and MailHog)

### Setup

#### 1. Clone and enter the project

```
git clone https://github.com/aditb1243/placement-portal.git
cd placement-portal
```

#### 2. Start Redis and MailHog

```
docker-compose up -d
```

#### 3. Backend

```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Flask runs on http://localhost:5000

#### 4. Frontend

```
cd frontend
npm install
npm run dev
```

Vue runs on http://localhost:8080

#### 5. Celery worker

```
cd backend
venv\Scripts\activate
celery -A tasks.celery_app worker --loglevel=info --pool=solo
```

#### 6. Celery beat

```
cd backend
venv\Scripts\activate
celery -A tasks.celery_app beat --loglevel=info
```

### Default Accounts

| Role  | Email               | Password |
| ----- | ------------------- | -------- |
| Admin | admin@placement.edu | admin123 |

Admin is created automatically on first run. Students and companies register through the UI.

### Services

- Flask API: http://localhost:5000
- Vue Frontend: http://localhost:8080
- MailHog UI: http://localhost:8025
- Redis: localhost:6379

### Stack

- Backend: Flask, SQLAlchemy, Flask-JWT-Extended
- Frontend: Vue 3, Bootstrap 5
- Database: SQLite (auto-created on startup)
- Cache/Broker: Redis (via Docker)
- Background Jobs: Celery
- Dev Mail: MailHog (via Docker)
