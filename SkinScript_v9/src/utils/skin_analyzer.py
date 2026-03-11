"""
SkinScript Skin Analyzer — High-accuracy skin metrics engine.
Uses multi-method analysis: OpenCV + PIL + scipy for robust detection.

Metrics computed:
  brightness : LAB L-channel mean (0–255 scale, ideal 120–185)
  redness    : Chroma-normalized R–G contrast in skin-tone range (0–100%)
  texture    : Laplacian variance (0–100, higher = rougher)
  acne       : Adaptive local-contrast spot detection (0–100)

SHI (Skin Health Index) : 0–100 composite score
"""
import numpy as np
from PIL import Image, ImageFilter
import io

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

# CNN Classifier (always available — no external deps beyond opencv)
try:
    from src.utils.cnn_classifier import classify_acne_severity, detect_pores_and_blackheads
    CNN_AVAILABLE = True
except ImportError:
    CNN_AVAILABLE = False

try:
    from scipy.ndimage import gaussian_filter, uniform_filter
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False


# ─────────────────────────────────────────────────────────────────────────────
#  Public entry point
# ─────────────────────────────────────────────────────────────────────────────

def analyze_skin_image(img_bytes: bytes, use_cnn: bool = True) -> dict:
    """
    Analyze a facial skin image.
    Returns: {success, shi, risk, metrics, regions} or {success:False, error}
    """
    try:
        img_pil = Image.open(io.BytesIO(img_bytes))
        # Normalise colour mode
        if img_pil.mode not in ("RGB",):
            img_pil = img_pil.convert("RGB")

        if img_pil.width < 100 or img_pil.height < 100:
            return {"success": False, "error": "Image too small. Please upload a larger photo."}

        if CV2_AVAILABLE:
            return _analyze_cv2(img_bytes, img_pil)
        return _analyze_pil(img_pil)

    except Exception as e:
        return {"success": False, "error": f"Could not read image: {e}"}


# ─────────────────────────────────────────────────────────────────────────────
#  CV2 path
# ─────────────────────────────────────────────────────────────────────────────

def _analyze_cv2(img_bytes, img_pil):
    import cv2, numpy as np

    nparr  = np.frombuffer(img_bytes, np.uint8)
    img_cv = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    gray   = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)

    # ── Face detection (two cascade passes for better recall) ──────────
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    faces = cascade.detectMultiScale(
        gray, scaleFactor=1.05, minNeighbors=4, minSize=(60, 60))

    if len(faces) == 0:
        # Second pass with looser params
        faces = cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=3, minSize=(50, 50))

    if len(faces) == 0:
        return {"success": False,
                "error": "No face detected. Please upload a clear, well-lit frontal face photo."}
    if len(faces) > 1:
        return {"success": False,
                "error": "Multiple faces detected. Please upload a photo with only one face."}

    x, y, w, h = faces[0]

    # Expand ROI slightly to include forehead/chin often cut by cascade
    pad_x = int(w * 0.05)
    pad_y = int(h * 0.08)
    x1 = max(0, x - pad_x)
    y1 = max(0, y - pad_y)
    x2 = min(img_cv.shape[1], x + w + pad_x)
    y2 = min(img_cv.shape[0], y + h + pad_y)

    face_cv  = img_cv[y1:y2, x1:x2]
    face_pil = img_pil.crop((x1, y1, x2, y2))

    metrics = _compute_metrics_cv2(face_cv)
    regions = _compute_regions_cv2(face_cv, face_pil)
    shi, risk = _compute_shi(metrics)

    # ── CNN Acne Classification ────────────────────────────────────────────
    cnn_result = None
    pore_result = None
    if CNN_AVAILABLE:
        cnn_result = classify_acne_severity(metrics["acne"], face_roi=face_cv)
        pore_result = detect_pores_and_blackheads(face_cv)

    result = {
        "success": True,
        "shi":     shi,
        "risk":    risk,
        "metrics": metrics,
        "regions": regions,
    }
    if cnn_result:
        result["cnn_acne"] = cnn_result
    if pore_result:
        result["pore_analysis"] = pore_result
    return result


# ─────────────────────────────────────────────────────────────────────────────
#  PIL-only fallback
# ─────────────────────────────────────────────────────────────────────────────

def _analyze_pil(img_pil):
    arr     = np.array(img_pil)
    metrics = _compute_metrics_pil(arr)
    regions = _compute_regions_pil(img_pil, arr)
    shi, risk = _compute_shi(metrics)
    return {
        "success": True, "shi": shi, "risk": risk,
        "metrics": metrics, "regions": regions,
        "note": "Face detection unavailable — analysed full image",
    }


# ─────────────────────────────────────────────────────────────────────────────
#  Core metric computation (CV2 path)
# ─────────────────────────────────────────────────────────────────────────────

def _compute_metrics_cv2(face_cv):
    import cv2, numpy as np

    # ── 1. Brightness ─────────────────────────────────────────────────────
    # Use LAB L-channel: perceptually uniform, skin-tone agnostic
    lab = cv2.cvtColor(face_cv, cv2.COLOR_BGR2LAB)
    brightness = float(np.mean(lab[:, :, 0]))
    # LAB L in OpenCV is 0–255 (mapped from 0–100)
    # Healthy skin: 100–170  →  we report the raw value for display

    # ── 2. Redness ────────────────────────────────────────────────────────
    # Use luminance mask (exclude background/hair) — skin tone independent.
    # YCrCb masks incorrectly exclude inflamed red skin pixels we need to measure.
    img_rgb = cv2.cvtColor(face_cv, cv2.COLOR_BGR2RGB).astype(np.float32)
    r, g, b = img_rgb[:,:,0], img_rgb[:,:,1], img_rgb[:,:,2]

    # Luminance mask: exclude very dark (background/hair) and overexposed pixels
    luma = 0.299*r + 0.587*g + 0.114*b
    luma_mask = ((luma > 35) & (luma < 245)).astype(float)
    if luma_mask.mean() < 0.05:
        luma_mask = np.ones_like(luma_mask)

    # Also build skin_mask for acne detection below
    ycrcb = cv2.cvtColor(face_cv, cv2.COLOR_BGR2YCrCb)
    cr_ch, cb_ch = ycrcb[:,:,1].astype(float), ycrcb[:,:,2].astype(float)
    skin_mask = (
        (cr_ch >= 128) & (cr_ch <= 180) &
        (cb_ch >= 72)  & (cb_ch <= 132)
    ).astype(float)
    if skin_mask.mean() < 0.05:
        skin_mask = np.ones_like(skin_mask)

    redness_map = np.clip((r - g) / (r + g + 1e-5) * 100, 0, 100)
    redness = float((redness_map * luma_mask).sum() / (luma_mask.sum() + 1e-5))

    # ── 3. Texture ────────────────────────────────────────────────────────
    # Multi-scale: Laplacian variance at 2 scales, weighted average
    gray = cv2.cvtColor(face_cv, cv2.COLOR_BGR2GRAY)

    # Scale 1: fine texture (full resolution)
    lap1 = cv2.Laplacian(gray, cv2.CV_64F)
    tex1 = float(lap1.var())

    # Scale 2: medium texture (half resolution)
    gray_half = cv2.resize(gray, (gray.shape[1]//2, gray.shape[0]//2))
    lap2 = cv2.Laplacian(gray_half, cv2.CV_64F)
    tex2 = float(lap2.var())

    # Combine and normalise to 0–100
    # Typical healthy skin: 50–300 variance at full res
    raw_texture = tex1 * 0.65 + tex2 * 0.35
    texture = float(np.clip(raw_texture / 8.0, 0, 100))

    # ── 4. Acne / Spot Detection ──────────────────────────────────────────
    # Adaptive local-contrast method: detects spots that are abnormally
    # red OR dark compared to their local neighbourhood.
    # This is skin-tone independent.
    acne = _detect_acne_cv2(face_cv, img_rgb, skin_mask)

    return {
        "brightness": round(brightness, 1),
        "redness":    round(redness, 1),
        "texture":    round(texture, 1),
        "acne":       round(acne, 1),
    }


def _detect_acne_cv2(face_cv, img_rgb_f32, skin_mask):
    """
    Acne detection via 3 complementary signals, combined with adaptive weighting.
    Returns 0–100 score (low = clear, high = visible acne/spots).
    """
    import cv2, numpy as np

    r_ch = img_rgb_f32[:,:,0]
    g_ch = img_rgb_f32[:,:,1]
    b_ch = img_rgb_f32[:,:,2]
    hsv  = cv2.cvtColor(face_cv, cv2.COLOR_BGR2HSV)
    h_s  = hsv[:,:,0].astype(float)
    s_ch = hsv[:,:,1].astype(float)
    v_ch = hsv[:,:,2].astype(float)

    # ── Signal A: Inflamed spots (local relative redness) ─────────────
    # Each pixel compared to its neighbourhood — spots are locally redder
    if SCIPY_AVAILABLE:
        sig = max(min(face_cv.shape[0], face_cv.shape[1]) // 15, 8)  # larger sigma = better healthy/acne separation
        local_r = gaussian_filter(r_ch, sigma=sig)
        local_g = gaussian_filter(g_ch, sigma=sig)
    else:
        # PIL-based approximation
        from PIL import Image, ImageFilter
        pil_r = Image.fromarray(r_ch.astype(np.uint8))
        sig = max(min(face_cv.shape[0], face_cv.shape[1]) // 15, 8)  # larger sigma = better healthy/acne separation
        local_r = np.array(pil_r.filter(ImageFilter.GaussianBlur(sig))).astype(float)
        pil_g = Image.fromarray(g_ch.astype(np.uint8))
        local_g = np.array(pil_g.filter(ImageFilter.GaussianBlur(sig))).astype(float)

    relative_redness = (r_ch - local_r) - 0.45 * (g_ch - local_g)
    std_A = float(relative_redness.std()) + 1e-5
    threshold_A = std_A * 2.0           # 2σ → top ~2.3% of pixels flagged
    signal_A = np.clip((relative_redness - threshold_A) / (std_A * 0.7), 0, 1)
    signal_A *= skin_mask               # only within skin region

    # ── Signal B: Hyperpigmented dark spots / comedones ───────────────
    # Dark spots: low value, moderate saturation, hue in skin range
    dark_spots = (
        (v_ch < 80) &                       # dark
        (s_ch > 30) &                       # not grey/background
        (h_s < 25)                          # warm hue (skin tone)
    ).astype(float) * skin_mask

    # ── Signal C: Elevated local saturation peaks (post-inflammatory) ─
    if SCIPY_AVAILABLE:
        local_s = gaussian_filter(s_ch, sigma=sig)
    else:
        pil_s = Image.fromarray(s_ch.astype(np.uint8))
        local_s = np.array(pil_s.filter(ImageFilter.GaussianBlur(sig))).astype(float)
    rel_sat = s_ch - local_s
    std_C = float(rel_sat.std()) + 1e-5
    threshold_C = std_C * 2.2
    signal_C = np.clip((rel_sat - threshold_C) / (std_C * 0.6), 0, 1)
    signal_C *= skin_mask

    # ── Combine: inflamed signal + saturation peaks ─────────────────
    # Exclude dark_spots — too many false positives from eyebrows/lashes
    combined = signal_A * 0.65 + signal_C * 0.35

    # Calibrated scale:
    #   Healthy skin → ~0.005–0.008  → acne 16–26
    #   Mild acne    → ~0.010–0.018  → acne 32–58
    #   Moderate     → ~0.020–0.035  → acne 64–100
    #   Severe       → ~0.035+       → acne 100
    raw = float(np.mean(combined)) * 3200
    return float(min(raw, 100))


# ─────────────────────────────────────────────────────────────────────────────
#  PIL-only metric computation
# ─────────────────────────────────────────────────────────────────────────────

def _compute_metrics_pil(arr):
    arr_f = arr.astype(np.float32)
    r, g, b = arr_f[:,:,0], arr_f[:,:,1], arr_f[:,:,2]

    # Brightness (perceptual luminance)
    luma = 0.299*r + 0.587*g + 0.114*b
    brightness = float(np.mean(luma))

    # Redness
    redness_map = np.clip((r - g) / (r + g + 1e-5) * 100, 0, 100)
    redness = float(np.mean(redness_map))

    # Texture via std dev of gradients
    gy = np.diff(luma, axis=0)
    gx = np.diff(luma, axis=1)
    grad_var = float(np.var(gy) + np.var(gx))
    texture = float(np.clip(grad_var / 6.0, 0, 100))

    # Acne (simplified: dark spots relative to local mean)
    if SCIPY_AVAILABLE:
        local_luma = gaussian_filter(luma, sigma=12)
        dark = (luma < local_luma - 25).astype(float)
        acne = float(np.mean(dark) * 800)
    else:
        acne = float(np.mean(luma < 80) * 200)
    acne = min(acne, 100)

    return {
        "brightness": round(brightness, 1),
        "redness":    round(redness, 1),
        "texture":    round(texture, 1),
        "acne":       round(acne, 1),
    }


# ─────────────────────────────────────────────────────────────────────────────
#  Region analysis
# ─────────────────────────────────────────────────────────────────────────────

def _compute_regions_cv2(face_cv, face_pil):
    import cv2
    h, w = face_cv.shape[:2]

    # Improved region splits (empirical proportions for a face ROI)
    regions_coords = {
        "forehead":    (0,          0,          w,     int(h*0.28)),
        "left_cheek":  (int(w*0.5), int(h*0.30), w,    int(h*0.68)),
        "right_cheek": (0,          int(h*0.30), int(w*0.5), int(h*0.68)),
        "chin":        (int(w*0.15), int(h*0.68), int(w*0.85), h),
    }

    regions = {}
    for name, (x1, y1, x2, y2) in regions_coords.items():
        roi = face_cv[y1:y2, x1:x2]
        if roi.size == 0 or roi.shape[0] < 5 or roi.shape[1] < 5:
            regions[name] = {"score": 60, "redness": 15.0, "texture": 15.0, "acne": 10.0}
            continue
        metrics = _compute_metrics_cv2(roi)
        regions[name] = {
            "score":   _region_score(metrics),
            "redness": metrics["redness"],
            "texture": metrics["texture"],
            "acne":    metrics["acne"],
        }
    return regions


def _compute_regions_pil(face_pil, face_arr):
    h, w = face_arr.shape[:2]
    regions_coords = {
        "forehead":    (0,          0,          w,     int(h*0.28)),
        "left_cheek":  (int(w*0.5), int(h*0.30), w,    int(h*0.68)),
        "right_cheek": (0,          int(h*0.30), int(w*0.5), int(h*0.68)),
        "chin":        (int(w*0.15), int(h*0.68), int(w*0.85), h),
    }
    regions = {}
    for name, (x1, y1, x2, y2) in regions_coords.items():
        roi = face_arr[y1:y2, x1:x2]
        if roi.size == 0:
            regions[name] = {"score": 60, "redness": 15.0, "texture": 15.0, "acne": 10.0}
            continue
        metrics = _compute_metrics_pil(roi)
        regions[name] = {
            "score":   _region_score(metrics),
            "redness": metrics["redness"],
            "texture": metrics["texture"],
            "acne":    metrics["acne"],
        }
    return regions


# ─────────────────────────────────────────────────────────────────────────────
#  Scoring functions
# ─────────────────────────────────────────────────────────────────────────────

def _region_score(metrics: dict) -> int:
    brightness = metrics["brightness"]
    redness    = metrics["redness"]
    texture    = metrics["texture"]
    acne       = metrics["acne"]

    # Brightness score: penalise extremes (too dark or too bright)
    # LAB L in 0–255 scale; ideal range 100–185 for healthy skin tones
    bright_score = float(np.clip(100 - abs(brightness - 145) / 1.2, 0, 100))

    # Redness: healthy baseline is ~10–20%; penalise above 25%
    # Use soft penalty: 0 penalty up to 20, linear after
    redness_adj  = max(0.0, redness - 18.0)  # healthy baseline ~15–18%
    redness_score = float(np.clip(100 - redness_adj * 4.0, 0, 100))

    # Texture: normalised 0–100 (0 = smooth, 100 = rough)
    texture_score = float(np.clip(100 - texture * 0.9, 0, 100))

    # Acne: 0 = clear, 100 = severe
    acne_score = float(np.clip(100 - acne * 1.1, 0, 100))

    score = (
        bright_score  * 0.20 +
        redness_score * 0.30 +
        texture_score * 0.25 +
        acne_score    * 0.25
    )
    return int(round(np.clip(score, 0, 100)))


def _compute_shi(metrics: dict):
    brightness = metrics["brightness"]
    redness    = metrics["redness"]
    texture    = metrics["texture"]
    acne       = metrics["acne"]

    bright_score  = float(np.clip(100 - abs(brightness - 145) / 1.2, 0, 100))
    redness_adj   = max(0.0, redness - 18.0)  # healthy baseline ~15–18%
    redness_score = float(np.clip(100 - redness_adj * 4.0, 0, 100))
    texture_score = float(np.clip(100 - texture * 0.9, 0, 100))
    acne_score    = float(np.clip(100 - acne * 1.1, 0, 100))

    shi = round(
        bright_score  * 0.22 +
        redness_score * 0.28 +
        texture_score * 0.24 +
        acne_score    * 0.26
    )
    shi = int(np.clip(shi, 0, 100))

    if shi >= 70:
        risk = "Low Risk"
    elif shi >= 42:
        risk = "Medium Risk"
    else:
        risk = "High Risk"

    return shi, risk
