# MusicLover

Full-stack web app for exploring music data with:
- Backend: Flask + Flask-RESTX + PostgreSQL
- Frontend: React + Vite + TypeScript
- External APIs: Last.fm and setlist.fm

## Implemented Features

- Public home page with app information.
- Authentication (register/login) with JWT.
- Authenticated artist search (Last.fm).
- Save artist to "My Artists" in PostgreSQL.
- My Artists list with actions:
  - Albums: artist top albums from Last.fm
  - Setlists: latest 20 setlists from setlist.fm

## Project Structure

- `backend/` Flask-RESTX API server
- `frontend/` React application
- `docker-compose.yml` local PostgreSQL service

## 1) Start PostgreSQL

From repo root:

```bash
docker compose up -d
```

## 2) Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and set your API values:
- `LASTFM_API_KEY`
- `LASTFM_SHARED_SECRET`
- `SETLISTFM_API_KEY` (optional, but recommended if setlist.fm starts rejecting requests)

Create DB tables:

```bash
flask --app run.py shell
```

Then in the Flask shell:

```python
from app.extensions import db
db.create_all()
exit()
```

Run backend:

```bash
python run.py
```

If you want to set it explicitly, run:

```bash
PORT=5003 python run.py
```

Swagger docs:
- http://localhost:5003/docs

## 3) Frontend Setup

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

App URL:
- http://localhost:5173

## Backend API (Main)

Auth:
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`

Artists:
- `GET /api/artists/search?q=<name>&limit=20`
- `GET /api/artists/top-albums?artist=<name>`
- `GET /api/artists/top-tracks?artist=<name>`

My Artists:
- `GET /api/my-artists`
- `POST /api/my-artists`
- `DELETE /api/my-artists/<artist_id>`
- `GET /api/my-artists/<artist_id>/albums`
- `GET /api/my-artists/<artist_id>/setlists`

All `/api/*` endpoints require bearer token except register/login.
