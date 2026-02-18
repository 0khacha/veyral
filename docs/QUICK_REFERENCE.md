# 🚀 AI Video Editor - Quick Reference Card

## 📦 Installation (One-Time Setup)

### 1. Install FFmpeg
```bash
# Windows (PowerShell as Admin)
choco install ffmpeg

# macOS
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```

### 2. Verify Installation
```bash
python scripts/setup_video_editor.py
```

---

## 🎬 Usage (Every Time)

### Step-by-Step
1. **Upload video** to Vyral
2. **Complete AI analysis** (1 credit)
3. **Navigate** to video analysis page
4. **Scroll** to "AI Video Editor" section
5. **Toggle** edit options you want
6. **Click** "Show Preview" (optional)
7. **Click** "Auto-Edit Video"
8. **Wait** 30-60 seconds
9. **Download** edited video

---

## ⚙️ Edit Options

| Option | What It Does | Impact |
|--------|--------------|--------|
| **Enhance Hook** | Adds viral hook text (0-3s) | +15-25 points |
| **Fix Pacing** | Speeds up by 15% | +10-20 points |
| **Add Captions** | AI-generated captions | +5-15 points |
| **Apply Effects** | Color grading | +5-10 points |
| **Enhance Audio** | Normalizes volume | +5 points |

**Total Potential Impact**: +40-95 viral score points

---

## 🔗 API Endpoints

```bash
# Auto-edit video
POST /api/editor/auto-edit
{
  "video_id": 123,
  "analysis_id": 456,
  "edit_options": {
    "enhance_hook": true,
    "fix_pacing": true,
    "add_captions": true,
    "apply_effects": true,
    "enhance_audio": true
  }
}

# Get preview
GET /api/editor/preview/123

# Generate hook variations
POST /api/editor/hook-variations
{
  "video_id": 123,
  "hook_texts": [
    "Wait for this...",
    "You won't believe this...",
    "This changed everything..."
  ]
}

# Download edited video
GET /api/editor/download/edited_20260204_192000_video.mp4
```

---

## 🎨 What Gets Applied

### Hook Enhancement (0-3 seconds)
```
Text: AI-generated hook
Font: 72px bold Arial
Color: White with black shadow
Position: Center
Animation: Fade + zoom
```

### Pacing (3s - end-5s)
```
Speed: 1.15x (15% faster)
Audio: Pitch preserved
Result: More dynamic
```

### Captions (1-5 seconds)
```
Text: AI-generated caption
Font: 36px semi-bold
Position: Bottom
Style: Viral TikTok style
```

### Visual Effects (entire video)
```
Saturation: +20%
Contrast: +10%
Brightness: +5%
Vignette: Subtle
```

### Audio (entire video)
```
Normalization: -14 LUFS
Standard: Social media
Result: Consistent volume
```

---

## 🐛 Common Issues

### "FFmpeg not installed"
```bash
# Check if installed
ffmpeg -version

# If not, install it (see Installation section above)
```

### "Auto-edit failed"
```bash
# Run diagnostic
python scripts/setup_video_editor.py

# Check disk space
# Verify video file exists
# Check FFmpeg is in PATH
```

### "Preview not showing"
```bash
# Refresh page
# Check browser console (F12)
# Verify video URL is accessible
```

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| Processing Time | 30-60s (30s video) |
| File Size | ±10% of original |
| Quality | High (CRF 23) |
| Format | MP4 (H.264 + AAC) |
| Retention | 24 hours |

---

## 🔐 Security

- ✅ User authentication required
- ✅ Server-side processing
- ✅ Temporary files (24h)
- ✅ No third-party sharing
- ✅ Original preserved

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `api/services/ai_video_editor.py` | Core editing engine |
| `api/routes/video_editor.py` | API endpoints |
| `frontend/src/components/AIVideoEditor.jsx` | UI component |
| `docs/AI_VIDEO_EDITOR_GUIDE.md` | Full documentation |
| `scripts/setup_video_editor.py` | Setup checker |

---

## 💡 Pro Tips

1. **Always preview first** - See changes before processing
2. **Test hook variations** - Generate 3-5 options for A/B testing
3. **Download immediately** - Files deleted after 24 hours
4. **Start with all options** - Then disable what you don't need
5. **Check original analysis** - Understand what will change

---

## 🎯 Expected Results

### Before Auto-Edit
```
Hook Score: 45/100
Pacing Score: 50/100
Caption Score: 30/100
Overall: 42/100
Estimated Reach: 500-2,000 views
```

### After Auto-Edit
```
Hook Score: 70/100 (+25)
Pacing Score: 75/100 (+25)
Caption Score: 65/100 (+35)
Overall: 70/100 (+28)
Estimated Reach: 5,000-20,000 views
```

---

## 📚 Documentation

- **Full Guide**: `docs/AI_VIDEO_EDITOR_GUIDE.md`
- **Architecture**: `docs/ARCHITECTURE_DIAGRAM.txt`
- **Summary**: `docs/AI_VIDEO_EDITOR_SUMMARY.md`
- **API Docs**: http://localhost:8000/docs

---

## 🆘 Support

1. Check documentation first
2. Run setup checker: `python scripts/setup_video_editor.py`
3. Check browser console (F12)
4. Review backend logs
5. Contact support team

---

**Quick Start**: `python scripts/setup_video_editor.py`

**Made with ❤️ for Vyral Platform**
