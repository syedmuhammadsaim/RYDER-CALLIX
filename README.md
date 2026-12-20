# RYDER-CALLIX

Every Call. Smarter Conversations.

AI-powered voice call center SaaS platform.

## Structure

- `frontend/` — React + Vite frontend
- `backend/` — FastAPI backend

## Backend setup

```bash
cd backend
python -m venv .venv
# activate venv
pip install -r requirements.txt
cp ../.env.example .env
# edit .env with your keys
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

## Environment variables

See `.env.example`. Never commit `.env` or secrets.

## Testing

```bash
cd backend
python -m pytest
```

## Notes

- PostgreSQL is supported via DATABASE_URL (e.g. `postgresql://user:pass@host/db`). SQLite is used by default for local dev.
- Deepgram and Gemini integrations require API keys; without them, voice features are disabled but the app still runs.
- Browser-based voice calling is not the same as telephone network calling. Telephony integration is future-ready via modular layer.