<p align="center">
  <img src="docs/logo.svg" alt="RYDER-CALLIX" width="96" height="96" />
</p>

<h1 align="center">RYDER-CALLIX</h1>

<p align="center">
  <strong>Every Call. Smarter Conversations.</strong><br />
  AI-powered voice call center SaaS for modern businesses.
</p>

<p align="center">
  <a href="https://github.com/syedmuhammadsaim/RYDER-CALLIX">
    <img src="https://img.shields.io/badge/status-active-success.svg" alt="Status" />
  </a>
  <a href="https://github.com/syedmuhammadsaim/RYDER-CALLIX">
    <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License" />
  </a>
  <a href="https://github.com/syedmuhammadsaim/RYDER-CALLIX">
    <img src="https://img.shields.io/badge/stack-React%20%2B%20FastAPI-61dafb.svg" alt="Stack" />
  </a>
</p>

---

## ✨ Overview

RYDER-CALLIX is an AI-powered voice call center platform. It answers customers, resolves queries, and escalates complex cases to a human — 24/7. Customers speak in the browser; the AI transcribes, thinks, and replies with a voice. Every call is stored with its transcript, duration, and outcome.

---

## 🚀 Features

- **Browser voice calls** — Start a call, speak, and hear the AI reply. No phone line required.
- **Speech-to-text** — Powered by Deepgram.
- **AI responses** — Powered by Google Gemini.
- **Text-to-speech** — Natural voice replies.
- **Call history & details** — Review past calls, transcripts, and durations.
- **Escalations** — Track and resolve cases that need a human.
- **AI configuration** — Tune prompts and behavior per deployment.
- **Analytics** — Call volume, durations, and success rates from real data.
- **Authentication** — Secure login, registration, and per-user data isolation.

---

## 🧱 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, React Router |
| Backend | FastAPI, SQLAlchemy, Pydantic |
| Database | SQLite (default), PostgreSQL (via `DATABASE_URL`) |
| Auth | JWT (python-jose), bcrypt |
| Voice | Deepgram (STT), Google Gemini (LLM), TTS provider |
| Styling | Custom CSS design system (no Bootstrap) |

---

## 📸 Screenshots

### Home

![Home](docs/screenshots/home.png)

### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

---

## 📁 Project Structure

```
RYDER-CALLIX/
├── backend/          # FastAPI backend
│   ├── app/          # Application code
│   ├── tests/        # Backend tests
│   └── requirements.txt
├── frontend/         # React + Vite frontend
│   ├── src/          # Source code
│   └── public/       # Static assets
├── .env.example      # Environment template
└── README.md
```

---

## 🛠️ Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- (Optional) Deepgram and Gemini API keys for voice features

### Backend setup

```bash
cd backend
python -m venv .venv
# activate the venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
# edit .env with your keys
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

### Frontend setup

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

Live preview: https://ryder-callix-942g8x-preview.freebuff.site

---

## 🔐 Environment Variables

See `.env.example`. Never commit `.env` or secrets. Key variables:

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Database connection string (SQLite default) |
| `SECRET_KEY` | Secret for JWT signing |
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Gemini model name |
| `DEEPGRAM_API_KEY` | Deepgram API key for STT |

---

## 🧪 Testing

```bash
cd backend
python -m pytest
```

Frontend build check:

```bash
cd frontend
npm run build
```

---

## 📝 Notes

- PostgreSQL is supported via `DATABASE_URL` (e.g. `postgresql://user:pass@host/db`). SQLite is used by default for local dev.
- Deepgram and Gemini integrations require API keys. Without them, voice features are disabled but the app still runs.
- Browser-based voice calling is not the same as telephone network calling. Telephony integration is future-ready via a modular layer.
- Real DB data is used throughout; empty states are shown when there is no data.

---

## 📄 License

MIT
