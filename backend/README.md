# Veyral Backend Service

The backend service for the Veyral platform, built with FastAPI and Python. It handles video analysis, user authentication, and serves the REST API.

## 🏗 Architecture

The backend is organized into a modular structure:

- **`main.py`**: Application entry point and configuration.
- **`routes/`**: API endpoint definitions (Auth, Videos, Analysis).
- **`services/`**: Business logic (Video processing, AI integration, etc.).
- **`core/`**: Core video processing library (formerly standalone).
- **`models/`**: Database models (SQLAlchemy) and Pydantic schemas.
- **`dependencies/`**: Dependency injection (Auth, DB session).

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL
- Redis (for background tasks)
- FFmpeg (installed and in PATH)

### Installation

1.  **Navigate to the backend directory:**
    ```bash
    cd backend
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r ../requirements.txt
    ```

4.  **Environment Variables:**
    Create a `.env` file in the project root (see `.env.example`).

### Running the Server

```bash
# From project root
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

## 🧪 Testing

Run tests using pytest:

```bash
pytest tests/
```

## 📚 API Documentation

See [API_DOCS.md](API_DOCS.md) for detailed endpoint documentation.
Or start the server and visit `http://localhost:8000/docs` for interactive Swagger UI.

## 🔑 Authentication

- **JWT** (JSON Web Tokens) used for session management.
- **Email Verification** required for account activation.

## 📝 Logging

Logs are written to stdout and `server.log`.
