import re

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

_reader = None

COMMON_INGREDIENT_WORDS = [
    "water", "aqua", "glycerin", "niacinamide", "salicylic acid", "retinol",
    "hyaluronic acid", "vitamin c", "ascorbic acid", "zinc", "panthenol",
    "ceramide", "peptide", "collagen", "aloe vera", "aloe barbadensis",
    "centella asiatica", "green tea", "tocopherol", "vitamin e",
    "lactic acid", "glycolic acid", "azelaic acid", "kojic acid",
    "sodium hyaluronate", "squalane", "jojoba", "rose hip", "argan oil",
    "titanium dioxide", "zinc oxide", "dimethicone", "cyclopentasiloxane",
    "butylene glycol", "propylene glycol", "carbomer", "xanthan gum",
    "sodium pca", "urea", "allantoin", "bisabolol", "ferulic acid",
    "benzoyl peroxide", "clindamycin", "tretinoin", "adapalene",
    "witch hazel", "tea tree", "benzoic acid", "phenoxyethanol"
]

def extract_ingredients(img_bytes: bytes) -> dict:
    """
    Extract ingredients from product label image using EasyOCR or fallback.
    Returns dict with 'ingredients' list and 'raw_text' string.
    """
    if EASYOCR_AVAILABLE:
        return _extract_with_easyocr(img_bytes)
    else:
        return _extract_mock(img_bytes)


def _extract_with_easyocr(img_bytes: bytes) -> dict:
    global _reader
    try:
        if _reader is None:
            _reader = easyocr.Reader(['en'], gpu=False, verbose=False)

        import numpy as np
        nparr = np.frombuffer(img_bytes, np.uint8)

        if CV2_AVAILABLE:
            import cv2
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        else:
            from PIL import Image
            import io
            img = np.array(Image.open(io.BytesIO(img_bytes)))

        results = _reader.readtext(img)
        raw_text = " ".join([r[1] for r in results])

        ingredients = parse_ingredients_from_text(raw_text)

        return {
            "ingredients": ingredients,
            "raw_text": raw_text,
            "method": "easyocr"
        }
    except Exception as e:
        return {
            "ingredients": [],
            "raw_text": f"OCR Error: {str(e)}",
            "method": "easyocr_failed"
        }


def _extract_mock(img_bytes: bytes) -> dict:
    """Demo fallback when EasyOCR is not installed"""
    demo_ingredients = [
        "Water", "Niacinamide", "Zinc PCA", "Glycerin",
        "Dimethicone", "Pentylene Glycol", "Tamarindus Indica Seed Gum",
        "Xanthan Gum", "Isoceteth-20", "Ethyl Linoleate",
        "PPG-5-Ceteth-20", "Tocopherol", "Sodium Hydroxide",
        "Carbomer", "Phenoxyethanol"
    ]
    return {
        "ingredients": demo_ingredients,
        "raw_text": "Demo mode: EasyOCR not installed. Showing sample ingredients.",
        "method": "demo"
    }


def parse_ingredients_from_text(text: str) -> list:
    """Parse ingredient names from raw OCR text"""
    # Find ingredients section
    text_lower = text.lower()
    ing_start = -1
    for marker in ["ingredients:", "ingredients :", "inci:", "composition:"]:
        idx = text_lower.find(marker)
        if idx >= 0:
            ing_start = idx + len(marker)
            break

    if ing_start >= 0:
        ing_text = text[ing_start:]
    else:
        ing_text = text

    # Split on common delimiters
    raw_parts = re.split(r'[,;•·\n]', ing_text)
    ingredients = []

    for part in raw_parts:
        cleaned = part.strip().strip("()[].")
        cleaned = re.sub(r'\s+', ' ', cleaned)
        # Filter out very short or numeric strings
        if len(cleaned) >= 3 and not cleaned.isdigit():
            # Title case
            ingredients.append(cleaned.title())

    # Deduplicate while preserving order
    seen = set()
    unique = []
    for ing in ingredients:
        lower = ing.lower()
        if lower not in seen:
            seen.add(lower)
            unique.append(ing)

    return unique[:35]  # limit
