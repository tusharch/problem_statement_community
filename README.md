# Foundry

Problem-first startup community — **FastAPI** backend + **React** client.

## Stack

- **Backend:** FastAPI, SQLAlchemy, JWT auth
- **Frontend:** React, Vite, React Router
- **DB:** SQLite (`foundry.db`)

## Quick start

### 1. Backend

```bash
cd problem_statement_community
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
cd backend && PYTHONPATH=. python seed.py && cd ..
./run_backend.sh
```

API: http://127.0.0.1:8000

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://127.0.0.1:5173

### Demo users

| User  | Password     |
|-------|--------------|
| alice | password123  |
| bob   | password123  |

## Features

- Sign up with LinkedIn (required), location, industry, technical/non-technical, resume or experience+education, optional photo
- **Free** — no payment / Paddle
- Browse **projects** and **people** only when signed in
- Home (signed in): recent + most liked only
- Comments, likes/dislikes, connections, inbox DMs

## Env (optional)

Copy `.env.example` to `.env` in project root:

```
SECRET_KEY=your-secret
```

## Legacy

The old Flask app in `app/` is deprecated. Use `backend/` + `frontend/` instead.
