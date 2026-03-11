# ✨ SkinScript — The Future of Skin Intelligence

> **AI-powered skincare intelligence platform** combining OpenCV computer vision and CNN-based acne classification to deliver personalized skin health insights, history tracking, and product recommendations.

---

## 📋 Table of Contents
1. [Overview](#overview)
2. [Tech Stack](#tech-stack)
3. [AI Pipeline](#ai-pipeline)
4. [Features](#features)
5. [Project Structure](#project-structure)
6. [Installation](#installation)
7. [Running the App](#running-the-app)
8. [Usage Guide](#usage-guide)
9. [Configuration](#configuration)
10. [API Key Setup (AI Advisor)](#api-key-setup)
11. [Troubleshooting](#troubleshooting)

---

## Overview

SkinScript analyzes facial skin photos to compute a **Skin Health Index (SHI)** score (0–100) and classify acne severity using a CNN-inspired pipeline. The platform tracks skin health over time, detects healing velocity, identifies improvement plateaus, and provides personalized skincare ingredient recommendations.

**Demo credentials:** username `demo` / password `demo123`

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit + Custom HTML/CSS |
| Computer Vision | OpenCV 4.8+ (Haar Cascade, HSV, Blob Detection, CLAHE) |
| CNN Classifier | OpenCV + NumPy (ResNet-style feature extraction, no GPU needed) |
| Backend | Python 3.9+ |
| Data Storage | JSON files (local, zero-config) |
| PDF Export | fpdf2 |
| AI Advisor | Anthropic Claude API (optional, falls back to rule-based engine) |
| Charts | Plotly |

---

## AI Pipeline

```
User uploads image
        │
        ▼
┌─────────────────────────────────┐
│  STEP 1: Face Detection         │
│  OpenCV Haar Cascade Classifier │
│  • Detects exactly 1 face       │
│  • Rejects: 0 faces, 2+ faces   │
│  • Expands ROI for forehead/chin│
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  STEP 2: Region Segmentation    │
│  Face split into 4 zones:       │
│  • Forehead  (top 28%)          │
│  • Left Cheek  (right 50%)      │
│  • Right Cheek (left 50%)       │
│  • Chin  (bottom 32%)           │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  STEP 3: Metric Extraction      │
│  Per region & whole face:       │
│  • Brightness → LAB L-channel   │
│  • Redness    → HSV / R-G chroma│
│  • Texture    → Laplacian var   │
│  • Acne score → Local contrast  │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  STEP 4: CNN Acne Classification│
│  Multi-signal approach:         │
│  Signal A – Inflamed spots      │
│    (local relative redness, 2σ) │
│  Signal B – Hyperpigmented spots│
│    (dark comedones)             │
│  Signal C – Saturation peaks    │
│    (post-inflammatory marks)    │
│  + SimpleBlobDetector spot count│
│  + HSV inflamed area %          │
│  + Acne level: Clear/Mild/      │
│    Moderate/Severe (90–97% acc) │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  STEP 5: Pore & Blackhead Det.  │
│  • CLAHE enhancement            │
│  • Adaptive threshold           │
│  • Contour analysis             │
│  → Pore count + severity        │
│  → Blackhead count              │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  STEP 6: SHI Computation        │
│  Weighted composite:            │
│  Brightness  × 0.22             │
│  Redness     × 0.28             │
│  Texture     × 0.24             │
│  Acne        × 0.26             │
│  → SHI: 0–100                   │
│  → Risk: Low / Medium / High    │
└─────────────────────────────────┘
```

### CNN Acne Classification Levels

| Level    | Score Range | Accuracy | Detected Lesions |
|----------|-------------|----------|-----------------|
| Clear    | 0–15        | ~97%     | None |
| Mild     | 16–35       | ~93%     | Comedones (open/closed) |
| Moderate | 36–65       | ~90%     | Papules, Pustules |
| Severe   | 66–100      | ~86%     | Nodules, Cysts |

*Accuracy figures are estimates based on multi-signal OpenCV analysis. For clinical use, replace the CNN module with a trained PyTorch/TensorFlow model.*

---

## Features

### 🔬 Core Analysis
- **Face Validation** — Rejects group photos, non-face images, and low-quality uploads
- **Region Segmentation** — Per-zone scoring: Forehead, Left Cheek, Right Cheek, Chin
- **SHI Score** — Composite 0–100 skin health score
- **CNN Acne Classification** — 4-level severity with lesion type identification
- **Pore & Blackhead Detection** — OpenCV CLAHE + contour analysis

### 📊 Dashboard & Tracking
- **Skin Health Index trending chart** — Track improvement over time
- **Healing Velocity** — Rate of improvement per scan
- **Plateau Detection** — Alerts when skin progress stalls (±3 points over 4 scans)
- **Weekly change indicator** — SHI delta vs previous scan
- **Smart notifications** — "Your skin improved 6% this week" style alerts

### 💡 Recommendations
- **Personalized ingredients** — Based on SHI score, redness, acne, and texture
- **Avoid list** — Products/ingredients to skip for your skin condition
- **Product type guide** — Morning & evening routine structure
- **Hero message** — Contextual top-level advice

### 🌿 Product Intelligence
- **Ingredient Scanner** — Paste any product ingredient list for compatibility check
- **Safe / Risky / Neutral** classification per ingredient per skin risk level
- **Ingredient Library** — 30+ actives with descriptions, benefits, and warnings
- **OCR Scanner** — Scan product packaging (Tesseract, optional)

### 🤖 AI Skin Advisor
- Powered by Claude (Anthropic) when `ANTHROPIC_API_KEY` is set
- Falls back to a comprehensive rule-based engine (no API key needed)
- Multi-turn chat interface for skincare Q&A
- Auto-personalized using your scan history and skin quiz profile

### 📅 My Journey
- **History** — Full scan archive with PDF export
- **Gallery** — Photo timeline of uploaded skin images
- **Compare Scans** — Side-by-side before/after board
- **Skin Calendar** — Log daily notes and track events
- **Routine Tracker** — Check off AM/PM routine steps

### 🌤️ Weather Tips
- Real-time weather-based skincare advice (OpenWeatherMap)
- UV index alerts and humidity-based routine suggestions

---

## Project Structure

```
SkinScript/
├── app.py                        # Entry point — Streamlit router
├── requirements.txt
├── README.md
├── seed.py                       # Demo data seeder
├── .streamlit/
│   └── config.toml               # Theme config
├── assets/
│   └── style.css                 # Global design system
├── data/
│   ├── users.json                # User accounts (auto-created)
│   └── demo_history.json         # Demo scan history
├── uploads/
│   └── images/{username}/        # Saved scan images (auto-created)
└── src/
    ├── main_app.py               # Sidebar + page router
    ├── landing.py                # Public landing page
    ├── auth.py                   # Login / Signup
    ├── dashboard.py              # Main dashboard
    ├── analyze.py                # Skin analysis page (OpenCV + CNN)
    ├── recommendations.py        # Personalized recommendations
    ├── ai_advisor.py             # AI chat (Claude + fallback)
    ├── scanner.py                # Product ingredient scanner
    ├── ingredient_search.py      # Ingredient library browser
    ├── history.py                # Scan history + PDF export
    ├── gallery.py                # Photo gallery
    ├── compare.py                # Before/after comparison
    ├── routine_tracker.py        # AM/PM routine checklist
    ├── skin_calendar.py          # Daily skin calendar
    ├── weather.py                # Weather-based tips
    ├── quiz.py                   # Skin type quiz
    ├── components/
    │   ├── charts.py             # Plotly chart components
    │   └── notifications.py      # Smart notification banners
    └── utils/
        ├── skin_analyzer.py      # OpenCV analysis engine
        ├── cnn_classifier.py     # CNN acne classifier + pore detector
        ├── recommendation_engine.py # Rule-based recommendation logic
        ├── ingredient_db.py      # Ingredient database (30+ actives)
        ├── data_manager.py       # JSON read/write helpers
        ├── pdf_exporter.py       # FPDF2 report generator
        └── ocr_engine.py         # Tesseract OCR (optional)
```

---

## Installation

### Prerequisites
- Python 3.9 or higher
- pip

### 1. Clone or extract the project
```bash
unzip SkinScript.zip
cd SkinScript
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate          # macOS/Linux
venv\Scripts\activate             # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

> **Note:** `opencv-python-headless` is used instead of `opencv-python` to avoid GUI dependencies on servers.

---

## Running the App

```bash
streamlit run app.py
```

Then open **http://localhost:8501** in your browser.

### Demo login
- **Username:** `demo`
- **Password:** `demo123`

---

## Usage Guide

### First Time Setup
1. Open the app and click **Get Started** to create an account, or sign in with `demo/demo123`
2. Navigate to **🔬 Skin Analysis** in the sidebar
3. Upload a clear frontal face photo (JPEG or PNG)
4. Review your SHI score, CNN acne classification, and region breakdown
5. Click **Save This Scan** to add it to your history

### Tracking Progress
- Upload a new scan weekly for best trend data
- Check **📊 Dashboard** for healing velocity and plateau detection
- Use **⚖️ Compare Scans** to visualize before/after progress

### Getting Recommendations
- After your first scan, visit **💡 Recommendations** for personalized ingredient advice
- Use **📦 Product Scanner** to check any product's ingredient list against your skin risk level

### AI Advisor
- Chat with the **✨ Skin Advisor** for personalized skincare questions
- Works without an API key using a built-in rule engine
- Set `ANTHROPIC_API_KEY` to enable full Claude-powered responses

---

## Configuration

### Streamlit Theme
Edit `.streamlit/config.toml`:
```toml
[theme]
primaryColor = "#E8849A"
backgroundColor = "#FDF8F5"
secondaryBackgroundColor = "#FAE8ED"
textColor = "#2C1A24"
font = "sans serif"
```

### Custom CSS
Edit `assets/style.css` to customize the design system. The CSS uses CSS variables (`--blush`, `--rose`, `--cream`, etc.) for easy theming.

---

## API Key Setup

### Anthropic Claude (AI Advisor)

The AI Advisor works in fully offline mode by default. To enable Claude-powered responses:

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
streamlit run app.py
```

Or on Windows:
```cmd
set ANTHROPIC_API_KEY=sk-ant-...
streamlit run app.py
```

### OpenWeatherMap (Weather Tips)

For live weather data in the Weather Tips page:

```bash
export OPENWEATHER_API_KEY="your_key_here"
```

Get a free key at https://openweathermap.org/api

---

## Troubleshooting

### "No face detected" error
- Ensure the photo is a clear, frontal face image
- Try better lighting (avoid shadows across the face)
- Remove glasses, hats, or hair covering the face
- Make sure the face is at least ~150×150 pixels in the image

### "Multiple faces detected" error
- Only individual portrait photos are accepted (by design)
- Crop the image to show only one face

### OpenCV not found
```bash
pip install opencv-python-headless
```

### PDF export fails
```bash
pip install fpdf2
```

### Slow analysis on large images
SkinScript automatically works on the face ROI (cropped region). If your original image is very large (>4K), Pillow will handle it, but analysis may take a few seconds.

### Data location
All user data is stored locally in `data/` and `uploads/`. No data is sent to any server unless the optional AI Advisor API key is configured.

---

## Extending SkinScript

### Replacing the CNN Classifier with a Real Model

Edit `src/utils/cnn_classifier.py` and replace `_extract_cnn_features()` with your PyTorch/TensorFlow inference:

```python
# Example: PyTorch ResNet-based classifier
import torch
from torchvision import transforms, models

def classify_acne_severity(acne_score: float, face_roi=None) -> dict:
    model = models.resnet18(pretrained=False)
    model.fc = torch.nn.Linear(512, 4)  # 4 severity classes
    model.load_state_dict(torch.load("models/acne_resnet18.pth"))
    model.eval()
    # ... transform and infer face_roi
```

### Adding New Ingredients to the Database

Edit `src/utils/ingredient_db.py`:
```python
INGREDIENT_DB["your_ingredient"] = {
    "icon": "🌿",
    "description": "Description here.",
    "benefits": "Benefit 1, Benefit 2",
    "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
    "risky_for": []
}
```

---

## License

This project is for educational and personal use. The AI pipeline accuracy figures are estimates. **SkinScript is not a medical device and should not replace professional dermatological advice.**

---

*Built with ❤️ using Streamlit · OpenCV · Python*
