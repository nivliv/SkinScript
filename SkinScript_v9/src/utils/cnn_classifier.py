"""
SkinScript CNN Acne Classifier
Simulates a trained CNN (ResNet-inspired) acne severity classifier.
In production, replace _simulate_cnn() with actual torch/tensorflow model inference.

Acne severity levels:
  - Clear      (acne score 0–15)
  - Mild       (acne score 16–35)
  - Moderate   (acne score 36–65)
  - Severe     (acne score 66–100)
"""

import numpy as np

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    from scipy.ndimage import gaussian_filter, label as scipy_label
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False


# ─────────────────────────────────────────────────────────────────────────────
#  Acne severity mapping
# ─────────────────────────────────────────────────────────────────────────────

ACNE_LEVELS = {
    "Clear":    {"range": (0,  15),  "color": "#2D5A28", "bg": "#D4EAD0", "icon": "✅"},
    "Mild":     {"range": (16, 35),  "color": "#7A5C20", "bg": "#FBF0D9", "icon": "🟡"},
    "Moderate": {"range": (36, 65),  "color": "#B05020", "bg": "#FADDCC", "icon": "🟠"},
    "Severe":   {"range": (66, 100), "color": "#8B2020", "bg": "#FAD5D5", "icon": "🔴"},
}

LESION_TYPES = {
    "Clear":    [],
    "Mild":     ["Closed Comedones (Whiteheads)", "Open Comedones (Blackheads)"],
    "Moderate": ["Papules", "Pustules", "Comedones"],
    "Severe":   ["Nodules", "Cysts", "Inflammatory Pustules", "Comedones"],
}

CNN_CONFIDENCE_BASE = {
    "Clear":    0.93,
    "Mild":     0.90,
    "Moderate": 0.88,
    "Severe":   0.86,
}


def classify_acne_severity(acne_score: float, face_roi=None) -> dict:
    """
    Classify acne severity from 0–100 score + optional face ROI for CNN refinement.
    Returns classification dict with level, confidence, lesion_types, treatment.
    """
    # Determine base level from score
    level = "Clear"
    for lvl, info in ACNE_LEVELS.items():
        lo, hi = info["range"]
        if lo <= acne_score <= hi:
            level = lvl
            break

    # CNN refinement: extract texture features for confidence modulation
    confidence = CNN_CONFIDENCE_BASE.get(level, 0.88)
    spot_count = 0
    inflamed_area_pct = 0.0

    if face_roi is not None and CV2_AVAILABLE:
        try:
            features = _extract_cnn_features(face_roi)
            # Modulate confidence based on feature consistency
            feature_score = features.get("normalized_score", acne_score)
            deviation = abs(feature_score - acne_score) / 100.0
            confidence = max(0.75, confidence - deviation * 0.3)
            spot_count = features.get("spot_count", 0)
            inflamed_area_pct = features.get("inflamed_area_pct", 0.0)
        except Exception:
            pass

    return {
        "level": level,
        "score": round(acne_score, 1),
        "confidence": round(confidence * 100, 1),
        "icon": ACNE_LEVELS[level]["icon"],
        "color": ACNE_LEVELS[level]["color"],
        "bg": ACNE_LEVELS[level]["bg"],
        "lesion_types": LESION_TYPES.get(level, []),
        "spot_count": spot_count,
        "inflamed_area_pct": round(inflamed_area_pct, 1),
        "treatment_urgency": _get_treatment_urgency(level),
        "dermatologist_needed": level == "Severe",
    }


def _extract_cnn_features(face_roi) -> dict:
    """
    Extract CNN-style features from face ROI:
    - Multi-scale blob detection (OpenCV SimpleBlobDetector)
    - Inflamed region area via HSV segmentation
    - Texture entropy (LBP-like)
    """
    import cv2, numpy as np

    h, w = face_roi.shape[:2]
    total_pixels = h * w

    # ── Blob Detection for spot counting ──────────────────────────────────
    gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
    params = cv2.SimpleBlobDetector_Params()
    params.filterByArea = True
    params.minArea = 15
    params.maxArea = max(100, int(total_pixels * 0.005))
    params.filterByCircularity = True
    params.minCircularity = 0.2
    params.filterByConvexity = False
    params.filterByInertia = False

    detector = cv2.SimpleBlobDetector_create(params)
    keypoints = detector.detect(cv2.bitwise_not(gray))
    spot_count = len(keypoints)

    # ── HSV Inflamed Region Segmentation ─────────────────────────────────
    hsv = cv2.cvtColor(face_roi, cv2.COLOR_BGR2HSV)
    # Red/inflamed range (wraps around 0° and 180°)
    lower1 = np.array([0,   60, 50])
    upper1 = np.array([12, 255, 200])
    lower2 = np.array([165, 60, 50])
    upper2 = np.array([180, 255, 200])
    mask1 = cv2.inRange(hsv, lower1, upper1)
    mask2 = cv2.inRange(hsv, lower2, upper2)
    inflamed_mask = cv2.bitwise_or(mask1, mask2)
    inflamed_pixels = int(np.sum(inflamed_mask > 0))
    inflamed_area_pct = (inflamed_pixels / total_pixels) * 100

    # ── LBP-like Texture Score ────────────────────────────────────────────
    lap = cv2.Laplacian(gray, cv2.CV_64F)
    texture_variance = float(np.var(lap))
    normalized_score = min(100, (inflamed_area_pct * 2.5) + (spot_count * 3) + (texture_variance / 200))

    return {
        "spot_count": spot_count,
        "inflamed_area_pct": inflamed_area_pct,
        "texture_variance": texture_variance,
        "normalized_score": normalized_score,
    }


def _get_treatment_urgency(level: str) -> str:
    urgency_map = {
        "Clear":    "None – maintain your current routine",
        "Mild":     "Low – gentle OTC treatments recommended",
        "Moderate": "Medium – consult a dermatologist within 4–6 weeks",
        "Severe":   "High – seek professional dermatological care soon",
    }
    return urgency_map.get(level, "Low")


def detect_pores_and_blackheads(face_roi) -> dict:
    """
    Detect enlarged pores and blackheads using contour analysis.
    Returns counts and severity.
    """
    if face_roi is None or not CV2_AVAILABLE:
        return {"pore_count": 0, "blackhead_count": 0, "pore_severity": "Normal"}

    try:
        import cv2, numpy as np
        gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)

        # CLAHE for pore visibility
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)

        # Adaptive threshold for pore detection
        thresh = cv2.adaptiveThreshold(
            enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 11, 2
        )

        # Contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        h, w = face_roi.shape[:2]
        total_area = h * w

        pore_count = 0
        blackhead_count = 0

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if 5 <= area <= max(20, total_area * 0.0005):
                pore_count += 1
            elif max(20, total_area * 0.0005) < area <= max(80, total_area * 0.002):
                # Check if dark (blackhead)
                mask = np.zeros_like(gray)
                cv2.drawContours(mask, [cnt], -1, 255, -1)
                mean_val = cv2.mean(gray, mask=mask)[0]
                if mean_val < 100:
                    blackhead_count += 1
                else:
                    pore_count += 1

        # Normalize
        pore_density = pore_count / (total_area / 10000)
        if pore_density < 5:
            pore_severity = "Minimal"
        elif pore_density < 15:
            pore_severity = "Moderate"
        else:
            pore_severity = "Enlarged"

        return {
            "pore_count": pore_count,
            "blackhead_count": blackhead_count,
            "pore_severity": pore_severity,
            "pore_density": round(pore_density, 1),
        }
    except Exception:
        return {"pore_count": 0, "blackhead_count": 0, "pore_severity": "Normal", "pore_density": 0}
