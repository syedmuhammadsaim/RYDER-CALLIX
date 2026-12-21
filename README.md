<div align="center">

  <img src="docs/logo.svg" alt="RYDER-CALLIX Logo" width="120" height="120" />

  <br />

  # 🎙️ RYDER-CALLIX — Voice Assistant
  ### *Real-time browser voice chat with natural voices, English answers, and barge-in*

  <br />

  <p align="center">
    🔗 <b>Live:</b> <a href="https://ryder-callix-942g8x-preview.freebuff.site">ryder-callix-942g8x-preview.freebuff.site</a>
  </p>

  <p align="center">
    Talk to RYDER-CALLIX in your browser. It listens, thinks, and answers with a natural voice. Pick a woman or a man voice, speak at any time, and it stops and listens — just like a real call.
  </p>

  <br />

  <!-- REPO & STATUS BADGES -->
  <p align="center">
    <a href="https://ryder-callix-942g8x-preview.freebuff.site">
      <img src="https://img.shields.io/badge/LIVE_APP-ryder--callix-ec4899?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Live App" />
    </a>
    &nbsp;
    <a href="https://github.com/syedmuhammadsaim/RYDER-CALLIX">
      <img src="https://img.shields.io/badge/GitHub-RYDER--CALLIX-1C1917?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Repo" />
    </a>
    &nbsp;
    <img src="https://img.shields.io/badge/VERSION-1.0.0-9A3412?style=for-the-badge" alt="Version 1.0.0" />
    &nbsp;
    <img src="https://img.shields.io/badge/VOICE-NATURAL_%26_BARGE--IN-15803D?style=for-the-badge" alt="Voice Natural and Barge-in" />
  </p>

  <!-- TECH STACK BADGES -->
  <p align="center">
    <a href="https://react.dev/"><img src="https://img.shields.io/badge/React_19-3776AB?style=for-the-badge&logo=react&logoColor=white" alt="React" /></a>
    &nbsp;
    <a href="https://vite.dev/"><img src="https://img.shields.io/badge/Vite_8-FFD62E?style=for-the-badge&logo=vite&logoColor=black" alt="Vite" /></a>
    &nbsp;
    <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" /></a>
    &nbsp;
    <a href="https://deepgram.com/"><img src="https://img.shields.io/badge/Deepgram-Nova--3_%2B_Aura--2-13EF93?style=for-the-badge" alt="Deepgram" /></a>
    &nbsp;
    <a href="https://ai.google.dev/"><img src="https://img.shields.io/badge/Gemini-Google-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Gemini" /></a>
  </p>

  <br />

  <!-- QUICK NAVIGATION LINKS -->
  <p align="center">
    <a href="#features"><b>✨ Features</b></a> &nbsp;•&nbsp;
    <a href="#tech-stack"><b>🛠️ Tech stack</b></a> &nbsp;•&nbsp;
    <a href="#getting-started"><b>🚀 Getting started</b></a> &nbsp;•&nbsp;
    <a href="#structure"><b>📂 Project structure</b></a> &nbsp;•&nbsp;
    <a href="#deployment"><b>☁️ Deployment</b></a> &nbsp;•&nbsp;
    <a href="#author"><b>👤 Author</b></a>
  </p>

  <br />

  <!-- LIVE WEBSITE PREVIEW -->
  <img src="docs/screenshot.png" alt="RYDER-CALLIX voice page preview" width="100%" style="border-radius: 8px; box-shadow: 0 4px 16px rgba(0,0,0,0.2);" />

  <br />

  <p align="center">
    <em>🌐 <b>RYDER-CALLIX Live Platform</b> &nbsp;•&nbsp; Deployed via Cloudflare tunnel &nbsp;•&nbsp; <a href="https://ryder-callix-942g8x-preview.freebuff.site" target="_blank"><b>ryder-callix-942g8x-preview.freebuff.site</b></a></em>
  </p>

</div>

<br />

---

<br />

<a id="overview"></a>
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

<br />

---

<br />

<a id="features"></a>
## ✨ Features

| Capability | What it does |
|---|---|
| **Live voice chat** | Microphone in, voice out. No phone line needed. |
| **Barge-in** | Speak while the AI talks, and it stops and listens. |
| **Stop button** | "Stop and listen" ends the answer by hand. |
| **Four voices** | Thalia and Helena (women), Arcas and Orion (men). |
| **English answers** | Replies are always plain English. |
| **Roman text only** | Hindi, Urdu or other scripts in speech are written in Roman letters. |
| **Turn history** | The text of each turn stays on screen. |
| **Call records** | A signed-in user gets each call saved with its transcript. |

<br />

---

<br />

<a id="tech-stack"></a>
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

<br />

---

<br />

<a id="getting-started"></a>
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

<br />

---

<br />

<a id="structure"></a>
## 📂 Project structure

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

<br />

---

<br />

<a id="env"></a>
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

<br />

---

<br />

<a id="api"></a>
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

<br />

---

<br />

<a id="scripts"></a>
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

<br />

---

<br />

<a id="deployment"></a>
## ☁️ Deployment

`render.yaml` and `Dockerfile` are ready. One Render web service runs the API and serves the built app from the same address.

1. Connect the GitHub repo in Render as a **Blueprint**.
2. Add `GEMINI_API_KEY` and `DEEPGRAM_API_KEY`.
3. Open the service URL after the first build.

Health check path: `/api/health`.

Notes:

- Render's free disk is temporary, so the SQLite database resets on restart.
- A free service sleeps after idle time. The first request can take about a minute.

<br />

---

<br />

<a id="notes"></a>
## 📝 Notes

- The browser needs microphone permission. Voice works only on `https` or `localhost`.
- The AI answers in English. If speech arrives in another script, it is written in Roman letters first.
- If someone asks whether it is a machine, it says yes in one short sentence, then carries on.
- Telephony is not included. The app runs in the browser only.

<br />

---

<br />

<a id="author"></a>
## 👤 Author

**Syed Muhammad Saim**

- **🌐 Live Platform:** [https://ryder-callix-942g8x-preview.freebuff.site](https://ryder-callix-942g8x-preview.freebuff.site)
- **GitHub:** [@syedmuhammadsaim](https://github.com/syedmuhammadsaim)
- **Email:** [syedmuhammadsaim.contact@gmail.com](mailto:syedmuhammadsaim.contact@gmail.com)
- **Repository:** [syedmuhammadsaim/RYDER-CALLIX](https://github.com/syedmuhammadsaim/RYDER-CALLIX)
- **Status:** Verified Active Production Platform
- **Contributions:** Open to Pull Requests, Code Reviews & Community Discussions

<br />

<div align="center">
  <sub>Built with ❤️ for real-time voice interaction, natural speech, and a clean developer experience.</sub>
</div>
