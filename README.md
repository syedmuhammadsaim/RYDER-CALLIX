# RYDER-CALLIX

**Every Call. Smarter Conversations.**

AI voice call center. Customers speak in the browser. The AI listens, thinks, and answers with a voice.

## Overview

RYDER-CALLIX is a voice assistant app with a FastAPI backend and a React frontend.
It does four things:

1. Records your voice in the browser.
2. Turns speech into text with Deepgram.
3. Gets an answer from Google Gemini.
4. Speaks the answer back to you.

The AI answers in **Roman English** (Latin letters), not in Hindi or Urdu script.

---

## Features

- **Voice call in the browser** — no phone line needed.
- **Speech to text** — Deepgram.
- **AI answers** — Google Gemini.
- **Voice replies** — text to speech, English voice for Roman text.
- **Call history** — transcript, duration, and outcome for each call.
- **Escalations** — cases that need a human.
- **AI settings** — change the prompt and the voice per account.
- **Analytics** — call volume, duration, and success rate from real data.
- **Login and registration** — each user sees only their own data.

---

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite, React Router |
| Backend | FastAPI, SQLAlchemy, Pydantic |
| Database | SQLite (default) or PostgreSQL |
| Auth | JWT, bcrypt |
| Voice | Deepgram (speech to text), Google Gemini (answers), TTS (voice) |
| Styling | Custom CSS |

---

## Quick start (Windows)

```bat
start.bat
```

The file starts the backend on `http://127.0.0.1:8000`, starts the frontend on `http://localhost:5173`, and opens the browser.

Keep the two server windows open. Press `Ctrl+C` in a window to stop that server.

---

## Manual setup

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env
# open .env and add your API keys
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

API docs: <http://127.0.0.1:8000/docs>

Health check: <http://127.0.0.1:8000/api/health>

### 2. Frontend

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

App: <http://localhost:5173>

Voice page: <http://localhost:5173/live-demo>

---

## Environment variables

Copy `.env.example` to `.env`. Never commit `.env`.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Secret for JWT signing |
| `DATABASE_URL` | Database connection string (SQLite by default) |
| `CORS_ORIGINS` | Frontend origins that may call the API |
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Gemini model name |
| `DEEPGRAM_API_KEY` | Deepgram API key for speech to text |
| `VITE_API_URL` | Backend URL for the frontend |
| `VITE_WS_URL` | Backend WebSocket URL for the voice page |

Without the Gemini and Deepgram keys, the app still runs but voice features are off.

---

## Project structure

```
RYDER-CALLIX/
├── backend/
│   ├── app/
│   │   ├── routers/       # API routes, including voice
│   │   ├── services/      # Gemini and voice logic
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/         # LiveDemo and the account pages
│   │   └── api.js
│   └── public/
├── .env.example
├── start.bat
└── README.md
```

---

## Deploy on Render (free)

The repo has `render.yaml` and a `Dockerfile`, so one Render web service runs the API
and serves the app from the same address.

1. Push this repo to GitHub.
2. In Render, choose **New → Blueprint** and pick this repo.
3. Add the two keys when Render asks: `GEMINI_API_KEY` and `DEEPGRAM_API_KEY`.
4. Wait for the first build, then open the service URL.

Health check path: `/api/health`. Render needs no other setting.

Notes:

- Render's free disk is temporary. The SQLite database resets when the service restarts.
- A free service sleeps after some minutes without traffic. The first request can take about a minute.

---

## Testing

```bash
cd backend
python -m pytest
```

```bash
cd frontend
npm run build
```

---

## Notes

- SQLite is the default for local work. Set `DATABASE_URL` to use PostgreSQL.
- Voice calls work in the browser, not over the telephone network.
- The voice page needs microphone permission from the browser.
