# Veyral API

FastAPI backend for the Veyral platform - AI-powered viral video optimization.

## Features

- ✅ JWT-based authentication with email verification
- ✅ Video upload and processing
- ✅ AI-powered video analysis (Google Gemini)
- ✅ Viral intelligence and trending topics
- ✅ Results storage and retrieval
- ✅ PostgreSQL database with SQLAlchemy ORM
- ✅ Secure OTP-based email verification

## Quick Start

### 1. Install Dependencies

```bash
cd ..
pip install -r requirements.txt
```

### 2. Set Up Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your API keys
```

### 3. Run API Server

```bash
# From the api directory
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or from the root directory
cd api
python -m uvicorn main:app --reload
```

API will be available at: http://localhost:8000

## API Documentation

Interactive API docs available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
api/
├── main.py                          # FastAPI application
├── config.py                        # Configuration settings
├── models/
│   ├── database.py                  # SQLAlchemy models
│   └── schemas.py                   # Pydantic schemas
├── routes/
│   ├── auth.py                      # Authentication endpoints
│   ├── videos.py                    # Video endpoints
│   └── analysis.py                  # Analysis endpoints
├── services/
│   ├── auth_service.py              # Authentication logic
│   ├── email_service.py             # Email verification
│   ├── otp_service.py               # OTP generation
│   ├── video_service.py             # Video processing
│   ├── enhanced_video_service.py    # Enhanced video analysis
│   ├── gemini_service.py            # Gemini AI integration
│   ├── enhanced_gemini_service.py   # Enhanced AI insights
│   ├── viral_intelligence.py        # Viral pattern analysis
│   ├── enhanced_viral_intelligence.py # Advanced viral intelligence
│   ├── viral_trends_fetcher.py      # YouTube trending topics
│   ├── metadata_extractor.py        # Video metadata extraction
│   ├── audio_analyzer.py            # Audio analysis
│   └── emotion_analyzer.py          # Emotion detection
└── dependencies/
    └── auth.py                      # Auth dependencies
```

## Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/verify-email` - Verify email with OTP
- `POST /api/auth/resend-otp` - Resend verification OTP
- `POST /api/auth/login` - Login and get tokens
- `GET /api/auth/me` - Get current user info

### Videos
- `POST /api/videos/upload` - Upload video for analysis
- `GET /api/videos` - List user's videos
- `GET /api/videos/{id}` - Get video details
- `DELETE /api/videos/{id}` - Delete video

### Analysis
- `POST /api/analysis/analyze/{video_id}` - Analyze video
- `GET /api/analysis/{video_id}` - Get analysis results

## Development

### Run with Docker

```bash
# From the root directory
docker-compose up --build
```

This starts:
- PostgreSQL on port 5432
- FastAPI on port 8000
- React Frontend on port 5173

### Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `DATABASE_URL` - PostgreSQL/SQLite connection string
- `GEMINI_API_KEY` - Google Gemini API key (required)
- `YOUTUBE_API_KEY` - YouTube API key (optional)
- `SECRET_KEY` - JWT secret key
- `AI_INSIGHTS_ENABLED` - Enable/disable AI features

## Security Features

- Bcrypt password hashing
- JWT token authentication
- OTP-based email verification
- Input sanitization and validation
- CORS protection
- Rate limiting ready

## Technologies

- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database operations
- **Pydantic** - Data validation
- **Google Gemini** - AI analysis
- **OpenCV** - Video processing
- **EasyOCR** - Text extraction
- **MoviePy** - Video manipulation

