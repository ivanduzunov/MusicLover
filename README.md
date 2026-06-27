# MusicLover

MusicLover is a full-stack web application for discovering artists and tracking your favorite artists in one place.

Tech stack:
- Backend: Flask + Flask-RESTX + SQLAlchemy + JWT
- Frontend: React + TypeScript + Vite
- Database: PostgreSQL (local via Docker Compose)
- External APIs: Last.fm and setlist.fm

## Implemented Features

- Public landing and authenticated application views
- Authentication flow (register, login, current user) with JWT-based route protection
- Artist search powered by Last.fm
- Save artists to personal "My Artists" collection
- Artist details from personal collection:
  - Top albums (Last.fm)
  - Latest setlists (setlist.fm)
- Modernized, music-themed frontend styling and UI polish

## Project Structure

- backend/: Flask API application
- frontend/: React web application
- docker-compose.yml: local PostgreSQL service
- .github/skills/: reusable workflow skills for testing/formatting gates

## Local Setup

### 1) Start PostgreSQL

From repo root:

```bash
docker compose up -d
```

### 2) Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set values in backend/.env:
- LASTFM_API_KEY
- LASTFM_SHARED_SECRET
- SETLISTFM_API_KEY

Create tables:

```bash
flask --app run.py shell
```

Then in shell:

```python
from app.extensions import db
db.create_all()
exit()
```

Run backend:

```bash
python run.py
```

Backend docs:
- http://localhost:5003/docs

### 3) Frontend Setup

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Frontend URL:
- http://localhost:5173

## Testing

### Frontend Tests

- Framework: Vitest + React Testing Library + jsdom
- Current focus: mocked-data unit tests for services, auth context, and protected routing

Run from repo root:

```bash
npm --prefix /Users/ivanuzunov/Projects/MusicLover/frontend run test
```

Or from frontend folder:

```bash
npm run test
```

### Backend Tests

- Framework: pytest
- Coverage focus: auth flows, artist endpoints, API edge cases, and external client behavior

Run:

```bash
cd /Users/ivanuzunov/Projects/MusicLover/backend && /Users/ivanuzunov/Projects/MusicLover/backend/.venv/bin/python -m pytest -q
```

## Workflow Skills (Automation)

Project includes reusable development skills:

- backend-test-gate
  - Runs backend unit tests after backend code changes
- frontend-test-gate
  - Runs frontend unit tests after frontend code changes
- python-format-gate
  - Applies Python formatting/import-order best practices after Python changes

These live in .github/skills/ and encode repeatable quality checks (decision points, completion criteria, and reporting templates).

## Main Backend API Endpoints

Auth:
- POST /api/auth/register
- POST /api/auth/login
- GET /api/auth/me

Artists:
- GET /api/artists/search?q=<name>&limit=20
- GET /api/artists/top-albums?artist=<name>
- GET /api/artists/top-tracks?artist=<name>

My Artists:
- GET /api/my-artists
- POST /api/my-artists
- DELETE /api/my-artists/<artist_id>
- GET /api/my-artists/<artist_id>/albums
- GET /api/my-artists/<artist_id>/setlists

All /api/* endpoints require bearer token except register/login.
