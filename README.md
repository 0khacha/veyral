# VEYRAL — AI-Powered Short-Form Video Intelligence

> Analyze, optimize, and dominate short-form content with real-time AI insights, trend intelligence, and viral pattern recognition.

---

## Overview

VEYRAL is a full-stack AI platform that helps content creators understand **why** videos go viral and **how** to replicate that success. It combines deep video analysis, real-time trend data from YouTube, and Gemini-powered coaching into a single, premium interface.

### Key Features

| Feature | Description |
|---|---|
| **Video Analysis** | Frame-by-frame hook scoring, pacing analysis, caption evaluation, and viral prediction |
| **AI Coach** | Conversational Gemini-powered coach that gives personalized, context-aware advice |
| **Trend Lab** | Real-time trending topics, cross-platform arbitrage gaps, and viral hook blueprints |
| **Sound Intelligence** | Live trending music and audio from YouTube Music — updated on every request |
| **Script Generator** | AI-generated viral scripts tailored to your niche and platform |
| **VEYRAL Intelligence** | Viral DNA extraction, retention engineering, and re-edit suggestions |

---

## Tech Stack

**Frontend**
- React 18 + Vite
- React Router v6
- Recharts (data visualization)
- Lucide React (icons)
- Vanilla CSS design system (dark mode, glassmorphism)

**Backend**
- FastAPI (Python 3.11+)
- SQLAlchemy + SQLite (zero-config, upgradeable to PostgreSQL)
- Google Gemini AI (`gemini-2.0-flash`)
- YouTube Data API v3 (real-time trends & sounds)
- JWT authentication

---

## Project Structure

```
veyral/
├── backend/
│   ├── core/               # Video processing engine (hooks, pacing, captions)
│   ├── models/             # SQLAlchemy models & Pydantic schemas
│   ├── routes/             # FastAPI route handlers
│   │   ├── auth.py         # Registration, login, JWT
│   │   ├── videos.py       # Upload & video management
│   │   ├── analysis.py     # AI analysis pipeline
│   │   ├── trends.py       # Trend Lab & Sound Intelligence
│   │   ├── veyral.py       # Premium VEYRAL intelligence
│   │   ├── ai_coach.py     # Conversational AI coach
│   │   ├── intelligence.py # Creator intelligence dashboard
│   │   ├── scripts.py      # Script generation
│   │   └── video_editor.py # AI video editing suggestions
│   ├── services/           # Business logic & external integrations
│   │   ├── viral_trends_fetcher.py     # YouTube API integration
│   │   ├── trend_intelligence_engine.py # AI trend discovery
│   │   ├── gemini_service.py           # Gemini AI wrapper
│   │   ├── veyral_core.py              # VEYRAL analysis engine
│   │   ├── video_service.py            # Video processing pipeline
│   │   └── ...
│   ├── config.py           # Environment-based configuration
│   └── main.py             # FastAPI app entry point
├── frontend/
│   └── src/
│       ├── components/     # Reusable UI components
│       ├── pages/          # Route-level page components
│       ├── services/       # API client (axios)
│       ├── contexts/       # React context (auth)
│       └── index.css       # Design system & global styles
├── scripts/                # Database utilities & setup helpers
├── docs/                   # Architecture & API documentation
├── .env.example            # Environment variable template
└── requirements.txt        # Python dependencies
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- A [Google Gemini API key](https://aistudio.google.com/app/apikey) (free tier works)
- A [YouTube Data API v3 key](https://console.cloud.google.com/) (free tier: 10,000 units/day)

### 1. Clone & Configure

```bash
git clone https://github.com/0khacha/veyral.git
cd veyral

# Copy and fill in your API keys
cp .env.example .env
```

Edit `.env`:
```env
SECRET_KEY=your-secret-key        # python -c "import secrets; print(secrets.token_hex(32))"
GEMINI_API_KEY=your-gemini-key
YOUTUBE_API_KEY=your-youtube-key
```

### 2. Backend Setup

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Start the API server
uvicorn backend.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`  
Interactive docs: `http://localhost:8000/docs`

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The app will be available at `http://localhost:5173`

---

## API Reference

All endpoints are prefixed with `/api/v1` and require a JWT Bearer token (except auth endpoints).

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/register` | Create a new account |
| `POST` | `/auth/login` | Authenticate and receive JWT |
| `GET` | `/videos` | List uploaded videos |
| `POST` | `/videos/upload` | Upload a video for analysis |
| `GET` | `/analysis/{id}` | Get analysis results |
| `POST` | `/analysis/{id}/request-ai` | Trigger AI deep analysis (costs 1 credit) |
| `GET` | `/trends` | Get trending topics (YouTube Shorts) |
| `GET` | `/trends/sounds` | Get trending music & audio |
| `GET` | `/trends/hashtags` | Get trending hashtags |
| `GET` | `/trends/arbitrage` | Get cross-platform arbitrage opportunities |
| `GET` | `/trends/hooks` | Get viral hook blueprints |
| `POST` | `/ai-coach/chat` | Chat with the AI coach |
| `GET` | `/health` | Health check |

Full interactive documentation is available at `/docs` when the server is running.

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | ✅ | JWT signing secret — generate with `secrets.token_hex(32)` |
| `GEMINI_API_KEY` | ✅ | Google Gemini AI key for analysis & coaching |
| `YOUTUBE_API_KEY` | ✅ | YouTube Data API v3 key for trends & sounds |
| `DATABASE_URL` | ❌ | Database connection string (defaults to SQLite) |
| `DEBUG` | ❌ | Enable debug mode (default: `false`) |
| `MONTHLY_FREE_CREDITS` | ❌ | AI credits per user per month (default: `5`) |

---

## Development

```bash
# Run backend with auto-reload
uvicorn backend.main:app --reload --port 8000

# Run frontend dev server
cd frontend && npm run dev

# Lint frontend
cd frontend && npm run lint
```

---

## Deployment

For production deployment:

1. Set `DEBUG=false` in your environment
2. Generate a strong `SECRET_KEY`
3. Use PostgreSQL by setting `DATABASE_URL=postgresql://user:pass@host/db`
4. Serve the frontend build (`npm run build`) via a CDN or static host
5. Run the backend behind a reverse proxy (nginx/Caddy) with HTTPS

---

## License

MIT — see [LICENSE](LICENSE) for details.
