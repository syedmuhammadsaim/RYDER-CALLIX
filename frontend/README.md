# RYDER-CALLIX — Frontend

React 19 + Vite frontend for RYDER-CALLIX.

## Commands

```bash
npm install
npm run dev -- --host 127.0.0.1 --port 5173   # dev server
npm run build                                  # production build
npm run preview                                # preview the build
npm run lint                                   # oxlint
```

Dev app: <http://localhost:5173>
Voice page: <http://localhost:5173/live-demo>

## Setup

The frontend reads the backend URLs from Vite env variables:

| Variable | Default in dev |
|---|---|
| `VITE_API_URL` | `http://localhost:8000` |
| `VITE_WS_URL` | `ws://localhost:8000` |

Put them in a `.env` file in this folder if your backend runs on a different host or port.

The backend must be running for login, data pages, and voice calls.

## Layout

```
src/
├── pages/        # Home, LiveDemo, Dashboard, Calls, Analytics, ...
├── components/   # Shared UI, e.g. Logo
├── api.js        # API and WebSocket helpers
├── auth.jsx      # Login state
└── index.css     # Design system
```

`src/pages/LiveDemo.jsx` holds the voice call UI. It opens a WebSocket to
`/api/voice/conversation` and streams microphone audio to the backend.

See the main `README.md` for full project setup.
