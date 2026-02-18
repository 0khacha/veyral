# AI Video Editor - Installation & Usage Guide

## 🎬 Overview

The **AI Video Editor** is a professional, hybrid video editing system that combines:
- **Canvas-based live preview** (frontend)
- **FFmpeg-powered processing** (backend)
- **AI-driven recommendations** (Gemini AI)

This feature automatically applies AI recommendations to your videos with one click.

---

## 📋 Prerequisites

### 1. FFmpeg Installation

FFmpeg is required for video processing. Install it based on your operating system:

#### **Windows**
```powershell
# Option 1: Using Chocolatey (recommended)
choco install ffmpeg

# Option 2: Manual installation
# 1. Download from https://ffmpeg.org/download.html
# 2. Extract to C:\ffmpeg
# 3. Add C:\ffmpeg\bin to PATH environment variable
```

#### **macOS**
```bash
# Using Homebrew
brew install ffmpeg
```

#### **Linux (Ubuntu/Debian)**
```bash
sudo apt update
sudo apt install ffmpeg
```

#### **Verify Installation**
```bash
ffmpeg -version
```

You should see FFmpeg version information if installed correctly.

---

## 🚀 Features

### 1. **Auto-Edit Video**
Automatically applies all AI recommendations:
- ✅ Hook enhancement (text overlays)
- ✅ Pacing adjustments (speed optimization)
- ✅ Caption overlays (viral-style text)
- ✅ Visual effects (color grading, filters)
- ✅ Audio normalization

### 2. **Live Canvas Preview**
Real-time preview of edits before processing:
- See text overlays in real-time
- Preview visual effects
- Scrub through timeline
- Toggle individual edits on/off

### 3. **Hook Variations Generator**
Generate multiple versions with different hooks for A/B testing

### 4. **Customizable Options**
Choose which edits to apply:
- Enhance Hook
- Fix Pacing
- Add Captions
- Apply Effects
- Enhance Audio

---

## 📖 Usage Guide

### Step 1: Upload & Analyze Video
1. Upload your video to Vyral
2. Wait for basic analysis to complete
3. Request AI analysis (costs 1 credit)

### Step 2: Open Video Editor
1. Navigate to video analysis page
2. Scroll to **AI Video Editor** section
3. Review the edit preview

### Step 3: Configure Edit Options
Toggle the edits you want to apply:
- **Enhance Hook**: Adds viral hook text in first 3 seconds
- **Fix Pacing**: Speeds up slow sections by 15-20%
- **Add Captions**: Adds AI-generated captions
- **Apply Effects**: Color grading for viral aesthetic
- **Enhance Audio**: Normalizes volume levels

### Step 4: Preview Changes
1. Click **"Show Preview"** to see live preview
2. Use play/pause controls to review
3. Scrub through timeline to check overlays

### Step 5: Auto-Edit
1. Click **"Auto-Edit Video"** button
2. Wait 30-60 seconds for processing
3. Download edited video when complete

---

## 🎨 What Gets Applied

### Hook Enhancement
```
- Text overlay with AI-generated hook
- Position: Center or top of frame
- Duration: 0-3 seconds
- Style: Bold, large font (72px)
- Shadow: Black drop shadow for readability
- Animation: Fade in with zoom
```

### Pacing Adjustments
```
- Speed factor: 1.15x (15% faster)
- Applied to: Main content (after hook)
- Preserves: Audio pitch
- Result: More dynamic, engaging pacing
```

### Caption Overlays
```
- AI-generated viral captions
- Position: Bottom of frame
- Duration: 1-5 seconds
- Style: Modern, readable font (36px)
- Shadow: Strong black shadow
```

### Visual Effects
```
- Saturation: +20%
- Contrast: +10%
- Brightness: +5%
- Vignette: Subtle edge darkening
- Result: Vibrant, eye-catching aesthetic
```

### Audio Enhancement
```
- Normalization: -14 LUFS (social media standard)
- Removes: Volume inconsistencies
- Result: Professional, consistent audio
```

---

## 🔧 Technical Details

### Backend Architecture
```
api/services/ai_video_editor.py
├── AIVideoEditor class
│   ├── auto_edit_video()      # Main editing function
│   ├── _create_edit_plan()    # Generate edit instructions
│   ├── _apply_edits()         # Execute FFmpeg commands
│   └── generate_hook_variations()  # A/B testing
```

### Frontend Architecture
```
frontend/src/components/AIVideoEditor.jsx
├── Canvas-based preview
├── Real-time overlay rendering
├── Edit options UI
└── Download management
```

### API Endpoints
```
POST /api/editor/auto-edit
  - Auto-edit video with AI recommendations

POST /api/editor/hook-variations
  - Generate multiple hook variations

GET /api/editor/preview/{video_id}
  - Get edit preview without processing

GET /api/editor/download/{filename}
  - Download edited video

GET /api/editor/status
  - Check FFmpeg availability
```

---

## 💡 Best Practices

### 1. **Start with Preview**
Always preview edits before processing to ensure they match your vision.

### 2. **Test Hook Variations**
Generate 3-5 hook variations and A/B test them on your platform.

### 3. **Customize Options**
Not all videos need all edits. Toggle options based on your specific needs.

### 4. **Check Original First**
Review AI analysis recommendations to understand what will be changed.

### 5. **Download Promptly**
Edited videos are temporary (24-hour retention). Download immediately.

---

## 🎯 Example Workflow

```
1. Upload video → "my_tiktok.mp4"
2. AI Analysis → Hook score: 45/100, Pacing score: 50/100
3. AI Recommendations:
   - "Add statement hook in first second"
   - "Increase pacing by 15%"
   - "Add trending captions"
4. Open Video Editor
5. Preview shows:
   - Hook text: "Wait for this..."
   - Speed: 1.15x
   - Caption: "This changed everything 🔥"
6. Click "Auto-Edit Video"
7. Download "edited_20260204_192000_my_tiktok.mp4"
8. Upload to TikTok/Instagram
9. Track performance
```

---

## 🐛 Troubleshooting

### "FFmpeg not installed" error
**Solution**: Install FFmpeg following the prerequisites section above.

### "Auto-edit failed" error
**Possible causes**:
- Video file corrupted
- Insufficient disk space
- FFmpeg not in PATH

**Solution**: 
1. Verify FFmpeg installation: `ffmpeg -version`
2. Check disk space
3. Try re-uploading video

### Preview not showing
**Solution**: 
- Refresh page
- Check browser console for errors
- Ensure video URL is accessible

### Edited video quality loss
**Solution**: 
The system uses CRF 23 (high quality). If you need higher quality, contact support.

---

## 📊 Performance

- **Processing time**: 30-60 seconds for 30-second video
- **File size**: Similar to original (±10%)
- **Quality**: High (CRF 23, AAC 128kbps audio)
- **Format**: MP4 (H.264 + AAC)
- **Compatibility**: All major social media platforms

---

## 🔐 Security & Privacy

- ✅ Videos processed server-side (secure)
- ✅ Temporary files auto-deleted after 24 hours
- ✅ User authentication required
- ✅ No third-party sharing
- ✅ Original videos preserved

---

## 🚧 Roadmap

### Coming Soon:
- [ ] Custom font selection
- [ ] Advanced color grading presets
- [ ] Audio replacement (trending sounds)
- [ ] Multi-language captions
- [ ] Batch processing
- [ ] Export to multiple formats
- [ ] Direct social media upload

---

## 💬 Support

Need help? Contact support or check:
- API Documentation: `/docs`
- GitHub Issues: [Link to repo]
- Discord Community: [Link]

---

## 📄 License

Part of the Vyral Platform - See LICENSE file for details.

---

**Built with ❤️ by the Vyral Team**
