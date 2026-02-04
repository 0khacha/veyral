# 🚀 Veyral - AI-Powered Viral Video Optimizer

> Transform your short-form videos into viral sensations with AI-powered insights and actionable recommendations.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![React](https://img.shields.io/badge/react-18+-blue.svg)

## 📖 Overview

**Veyral** is an intelligent SaaS platform that analyzes short-form videos (TikTok, Instagram Reels, YouTube Shorts) and provides data-driven insights to maximize virality and engagement. Upload your video and receive comprehensive analysis including viral scores, hook optimization, pacing metrics, and AI-powered recommendations.

## ✨ Key Features

- **🎯 Viral Score Analysis** - Get a 0-100 score predicting your video's viral potential
- **🔥 Hook Optimization** - Analyze and optimize the critical first 3 seconds
- **⚡ Pacing Intelligence** - Scene changes, retention metrics, and cuts per second analysis
- **💬 Caption & Text Analysis** - OCR-powered hashtag and keyword optimization
- **🤖 AI Coach Insights** - Powered by Google Gemini for personalized recommendations
- **📊 Trending Topics** - Real-time YouTube Shorts trending analysis
- **🔒 Secure Authentication** - Email verification with OTP security
- **📈 Video Dashboard** - Track all your analyzed videos in one place

## 🛠️ Tech Stack

### Backend
- **FastAPI** - High-performance Python web framework
- **PostgreSQL** - Robust relational database
- **Google Gemini AI** - Advanced AI analysis and insights
- **OpenCV** - Video processing and analysis
- **EasyOCR** - Text extraction from videos
- **MoviePy** - Video manipulation
- **Whisper** - Audio transcription

### Frontend
- **React 18** - Modern UI framework
- **Vite** - Lightning-fast build tool
- **React Router** - Client-side routing
- **Recharts** - Beautiful data visualizations
- **Lucide React** - Clean, modern icons

### Infrastructure
- **Docker** - Containerized deployment
- **Docker Compose** - Multi-container orchestration

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Node.js 16+ and npm
- Docker and Docker Compose (for containerized deployment)
- Google Gemini API key ([Get it free](https://aistudio.google.com/app/apikey))
- YouTube API key (optional, for trending topics)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/0khacha/veyral.git
   cd veyral/viral-video-optimizer
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   YOUTUBE_API_KEY=your_youtube_api_key_here
   DATABASE_URL=postgresql://user:password@localhost:5432/veyral_db
   ```

3. **Run with Docker (Recommended)**
   ```bash
   docker-compose up --build
   ```
   
   The application will be available at:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

4. **Or run manually**
   
   **Backend:**
   ```bash
   pip install -r requirements.txt
   cd api
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```
   
   **Frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## � Documentation

- **[Quick Start Guide](./QUICK_START.md)** - Get up and running in 5 minutes
- **[API Documentation](./docs/API_DOCUMENTATION.md)** - Complete API reference
- **[Deployment Guide](./docs/DEPLOYMENT.md)** - Production deployment instructions
- **[Troubleshooting](./TROUBLESHOOTING.md)** - Common issues and solutions
- **[Testing Guide](./docs/TESTING_GUIDE.md)** - How to test the application

## 🎯 How It Works

1. **Upload** - Upload your short-form video (MP4, MOV, AVI)
2. **Analyze** - AI processes your video analyzing hooks, pacing, captions, and more
3. **Optimize** - Receive actionable insights and recommendations
4. **Improve** - Apply suggestions and re-upload to track improvements

## 📊 Project Structure

```
viral-video-optimizer/
├── api/                      # FastAPI backend
│   ├── routes/              # API endpoints
│   ├── services/            # Business logic
│   ├── models/              # Database models
│   └── dependencies/        # Shared dependencies
├── backend/                 # Video analysis modules
│   ├── video_processor.py   # Core video processing
│   ├── hook_analyzer.py     # Hook analysis
│   ├── pacing_analyzer.py   # Pacing metrics
│   └── caption_analyzer.py  # OCR and caption analysis
├── frontend/                # React frontend
│   ├── src/
│   │   ├── pages/          # Page components
│   │   ├── components/     # Reusable components
│   │   ├── contexts/       # React contexts
│   │   └── services/       # API services
├── docs/                    # Documentation
├── scripts/                 # Utility scripts
├── tests/                   # Test files
└── docker-compose.yml       # Docker configuration
```

## 🔐 Security Features

- **Email Verification** - OTP-based email verification
- **Secure Authentication** - JWT tokens with bcrypt password hashing
- **Input Sanitization** - Protection against injection attacks
- **Rate Limiting** - Prevent brute-force attacks
- **CORS Protection** - Configured CORS policies

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Google Gemini AI for powerful AI insights
- OpenCV community for video processing tools
- FastAPI team for the excellent web framework
- React team for the amazing frontend library

## � Contact

For questions or support, please open an issue on GitHub.

---

**Made with ❤️ by the Veyral Team**
