<div align="center">

<img src="docs/logo.svg" width="88" alt="RYDER-CALLIX logo" />

# RYDER-CALLIX

**A browser voice assistant. You speak, it listens, thinks, and answers with a natural voice.**

[✨ Features](#-features) · [🛠️ Stack](#-tech-stack) · [🚀 Getting started](#-getting-started) · [☁️ Deploy](#-deployment) · [👤 Author](#-author)

[![Open the live app](https://img.shields.io/badge/%E2%96%B6%20Live%20App-ec4899?style=for-the-badge)](https://ryder-callix-942g8x-preview.freebuff.site)

![React](https://img.shields.io/badge/React-19-0f172a?style=flat-square&logo=react&logoColor=61DAFB)
![Vite](https://img.shields.io/badge/Vite-8-0f172a?style=flat-square&logo=vite&logoColor=FFD62E)
![FastAPI](https://img.shields.io/badge/FastAPI-0f172a?style=flat-square&logo=fastapi&logoColor=009688)
![Deepgram](https://img.shields.io/badge/Deepgram-Nova--3%20%2B%20Aura--2-13EF93?style=flat-square)
![Gemini](https://img.shields.io/badge/Gemini-Google-4285F4?style=flat-square&logo=googlegemini&logoColor=white)

<img src="docs/screenshot.png" width="620" alt="RYDER-CALLIX voice page" />

  <p align="center">
    <em>🌐 <b>RYDER-CALLIX Live App</b> &nbsp;•&nbsp; <a href="https://ryder-callix-942g8x-preview.freebuff.site" target="_blank"><b>ryder-callix-942g8x-preview.freebuff.site</b></a></em>
  </p>

</div>

---

## 📑 Table of contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech stack](#-tech-stack)
- [Getting started](#-getting-started)
- [Project structure](#-project-structure)
- [Environment variables](#-environment-variables)
- [Voice WebSocket API](#-voice-websocket-api)
- [Scripts](#-scripts)
- [Deployment](#-deployment)
- [Notes](#-notes)
- [Author](#-author)

---

## 📖 Overview

RYDER-CALLIX is a small full-stack app for real-time voice chat.

| Step | What happens |
|---|---|
| 1 | The browser captures the microphone as raw PCM audio. |
| 2 | The audio goes to the backend over a WebSocket. |
| 3 | Deepgram turns speech into text. |
| 4 | Google Gemini writes the answer in English. |
| 5 | Deepgram Aura-2 speaks the answer back. |

The home page is the voice page. There is one section and one job: talk.

---

## ✨ Features

- **Live voice chat** — microphone in, voice out. No phone line needed.
- **Barge-in** — speak while the AI talks, and it stops and listens.
- **Stop button** — "Stop and listen" ends the answer by hand.
- **Four voices** — Thalia and Helena (women), Arcas and Orion (men).
- **English answers** — replies are always plain English.
- **Roman text only** — Hindi, Urdu or other scripts in speech are written in Roman letters.
- **Turn history** — the text of each turn stays on screen.
- **Call records** — a signed-in user gets each call saved with its transcript.

---

## 🛠️ Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite 8, React Router |
| Backend | FastAPI, SQLAlchemy, Pydantic |
| Realtime | WebSocket, 16 kHz mono linear16 PCM |
| Speech to text | Deepgram Nova-3 (live stream) |
| Answers | Google Gemini |
| Voice | Deepgram Aura-2 (streamed PCM) |
| Database | SQLite (default) or PostgreSQL |
| Auth | JWT, bcrypt |

---

## 🚀 Getting started

### Windows (one click)

```bat
start.bat
```

The file starts the backend on `http://127.0.0.1:8000`, starts the frontend on `http://localhost:5173`, and opens the browser. Keep both windows open.

### Manual setup

**Backend**

```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env     # then add your API keys
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Health check: `http://127.0.0.1:8000/api/health`
- API docs: `http://127.0.0.1:8000/docs`

**Frontend**

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

- App: `http://localhost:5173`

---

## 📁 Project structure

```
RYDER-CALLIX/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app, serves the built frontend
│   │   ├── config.py               # Settings from .env
│   │   ├── routers/
│   │   │   ├── voice_conversation.py   # WebSocket voice session
│   │   │   ├── voice.py                # One-shot voice endpoints
│   │   │   └── ...                     # auth, calls, analytics, settings
│   │   └── services/
│   │       ├── voice_service.py    # Prompts, voices, Gemini calls
│   │       └── voice_stream.py     # Deepgram STT and TTS streams
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   ├── audio-worklet.js        # Microphone to 16 kHz PCM
│   │   └── favicon.svg
│   └── src/
│       ├── App.jsx                 # Routes
│       ├── api.js                  # API and WebSocket URLs
│       └── pages/LiveDemo.jsx      # The voice page
├── docs/
│   ├── logo.svg                    # Project logo
│   └── screenshot.png              # Voice page screenshot
├── Dockerfile                      # Frontend build + backend runtime
├── render.yaml                     # Render blueprint
├── start.bat                       # Windows one-click start
└── .env.example
```

---

## ⚙️ Environment variables

Copy `.env.example` to `.env`. Never commit `.env`.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Secret for JWT signing |
| `DATABASE_URL` | Database connection string (SQLite by default) |
| `CORS_ORIGINS` | Origins allowed to call the API |
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Gemini model name |
| `DEEPGRAM_API_KEY` | Deepgram key for speech to text and voice |
| `VITE_API_URL` | Backend URL for the frontend build |
| `VITE_WS_URL` | Backend WebSocket URL for the frontend build |

Without the Gemini and Deepgram keys the app starts, but voice features stay off.

---

## 🔌 Voice WebSocket API

Endpoint: `WS /api/voice/conversation?token=<jwt>`

**Client sends**

| Message | Meaning |
|---|---|
| `{"type":"start","voice":"female\|female2\|male\|male2","language":"auto","history":[]}` | Open a session |
| binary frames | 16 kHz mono linear16 PCM |
| `{"type":"text","text":"..."}` | Text turn |
| `{"type":"interrupt"}` | Stop the current answer |
| `{"type":"end_call"}` | Close the session |

**Server sends**

| Message | Meaning |
|---|---|
| `{"type":"session_started", ...}` | Session is ready |
| `{"type":"transcript","role":"user\|assistant","text":"...","final":true}` | Turn text |
| `{"type":"status","state":"processing\|speaking\|listening"}` | State change |
| `{"type":"interrupt"}` | Drop local audio now |
| binary frames | 16 kHz mono linear16 PCM of the answer |

---

## 📜 Scripts

**Frontend**

```bash
npm run dev      # dev server
npm run build    # production build
npm run preview  # preview a build
npm run lint     # oxlint
```

**Backend**

```bash
python -m pytest                      # tests
python -m uvicorn app.main:app --reload
```

---

## ☁️ Deployment

`render.yaml` and `Dockerfile` are ready. One Render web service runs the API and serves the built app from the same address.

1. Connect the GitHub repo in Render as a **Blueprint**.
2. Add `GEMINI_API_KEY` and `DEEPGRAM_API_KEY`.
3. Open the service URL after the first build.

Health check path: `/api/health`.

Notes:

- Render's free disk is temporary, so the SQLite database resets on restart.
- A free service sleeps after idle time. The first request can take about a minute.

---

## 📝 Notes

- The browser needs microphone permission. Voice works only on `https` or `localhost`.
- The AI answers in English. If speech arrives in another script, it is written in Roman letters first.
- If someone asks whether it is a machine, it says yes in one short sentence, then carries on.
- Telephony is not included. The app runs in the browser only.

---

## 👤 Author

**Syed Muhammad Saim**

- **🌐 Live Platform:** [https://ryder-callix-942g8x-preview.freebuff.site](https://ryder-callix-942g8x-preview.freebuff.site)
- **GitHub:** [@syedmuhammadsaim](https://github.com/syedmuhammadsaim)
- **Email:** [syedmuhammadsaim.contact@gmail.com](mailto:syedmuhammadsaim.contact@gmail.com)
- **Repository:** [syedmuhammadsaim/RYDER-CALLIX](https://github.com/syedmuhammadsaim/RYDER-CALLIX)
- **Status:** Verified Active Production Platform
- **Contributions:** Open to Pull Requests, Code Reviews & Community Discussions
