"""
Ingredient database with descriptions, benefits, and skin compatibility rules.
"""

INGREDIENT_DB = {
    "niacinamide": {
        "icon": "🌿",
        "description": "A form of Vitamin B3 that helps minimize pores, control oil, and improve uneven skin tone.",
        "benefits": "Reduces redness, minimizes pores, brightens skin, strengthens barrier",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "salicylic acid": {
        "icon": "🔬",
        "description": "A BHA (beta hydroxy acid) that exfoliates inside pores, making it ideal for acne-prone skin.",
        "benefits": "Unclogs pores, reduces acne, exfoliates dead skin cells",
        "safe_for": ["Medium Risk", "Low Risk"],
        "risky_for": ["High Risk"]  # may be too harsh for compromised skin
    },
    "hyaluronic acid": {
        "icon": "💧",
        "description": "A powerful humectant that draws moisture into the skin and plumps fine lines.",
        "benefits": "Deep hydration, plumping effect, suitable for all skin types",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "retinol": {
        "icon": "⚡",
        "description": "A vitamin A derivative that accelerates cell turnover, reduces wrinkles and hyperpigmentation.",
        "benefits": "Anti-aging, reduces fine lines, evens skin tone",
        "safe_for": ["Low Risk"],
        "risky_for": ["High Risk", "Medium Risk"]
    },
    "glycerin": {
        "icon": "🫧",
        "description": "A gentle humectant that attracts water to the skin's surface and locks in moisture.",
        "benefits": "Hydrating, soothing, suitable for sensitive skin",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "vitamin c": {
        "icon": "🍊",
        "description": "An antioxidant that brightens skin, boosts collagen, and protects against UV damage.",
        "benefits": "Brightening, anti-aging, antioxidant protection",
        "safe_for": ["Low Risk", "Medium Risk"],
        "risky_for": ["High Risk"]
    },
    "ascorbic acid": {
        "icon": "🍋",
        "description": "Pure form of Vitamin C — highly effective but can be irritating at high concentrations.",
        "benefits": "Potent brightening, collagen synthesis, antioxidant",
        "safe_for": ["Low Risk"],
        "risky_for": ["High Risk"]
    },
    "ceramide": {
        "icon": "🛡️",
        "description": "Lipids that form the skin's protective barrier, preventing moisture loss and irritation.",
        "benefits": "Barrier repair, moisture retention, anti-irritation",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "peptide": {
        "icon": "🧬",
        "description": "Short chains of amino acids that signal skin to produce more collagen and elastin.",
        "benefits": "Firming, anti-aging, supports collagen production",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "centella asiatica": {
        "icon": "🌱",
        "description": "An herb known for its calming, healing, and anti-inflammatory properties.",
        "benefits": "Soothing, wound healing, redness reduction",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "aloe vera": {
        "icon": "🌵",
        "description": "A plant extract with soothing, hydrating, and mild antimicrobial properties.",
        "benefits": "Cooling, calming, hydrating, UV soothing",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "zinc oxide": {
        "icon": "☀️",
        "description": "A mineral sunscreen ingredient that blocks UVA and UVB rays and calms inflammation.",
        "benefits": "Sun protection, anti-inflammatory, calming for rosacea",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "titanium dioxide": {
        "icon": "🌤️",
        "description": "A physical UV filter that sits on the skin's surface to reflect UV radiation.",
        "benefits": "Broad-spectrum sun protection, non-irritating",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "glycolic acid": {
        "icon": "🧪",
        "description": "An AHA (alpha hydroxy acid) that exfoliates the skin's surface to reveal brighter skin.",
        "benefits": "Exfoliation, brightening, smoothing texture",
        "safe_for": ["Low Risk", "Medium Risk"],
        "risky_for": ["High Risk"]
    },
    "lactic acid": {
        "icon": "🥛",
        "description": "A milder AHA that gently exfoliates while also hydrating the skin.",
        "benefits": "Gentle exfoliation, hydration, brightening",
        "safe_for": ["Low Risk", "Medium Risk"],
        "risky_for": ["High Risk"]
    },
    "benzoyl peroxide": {
        "icon": "💊",
        "description": "An antibacterial agent that kills acne-causing bacteria and reduces breakouts.",
        "benefits": "Acne treatment, antimicrobial",
        "safe_for": ["Medium Risk"],
        "risky_for": ["High Risk", "Low Risk"]  # bleaching, irritation
    },
    "tocopherol": {
        "icon": "🌾",
        "description": "Vitamin E — an antioxidant that protects skin cells and supports healing.",
        "benefits": "Antioxidant, soothing, healing support",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "squalane": {
        "icon": "💫",
        "description": "A lightweight, skin-identical oil that hydrates without clogging pores.",
        "benefits": "Non-comedogenic hydration, skin softening, stable emollient",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "dimethicone": {
        "icon": "🪞",
        "description": "A silicone that forms a protective layer on skin, locking in moisture.",
        "benefits": "Smoothing, protective barrier, prevents moisture loss",
        "safe_for": ["Low Risk", "Medium Risk"],
        "risky_for": []
    },
    "phenoxyethanol": {
        "icon": "🔒",
        "description": "A widely used preservative that prevents microbial growth in skincare products.",
        "benefits": "Product preservation, antimicrobial at safe concentrations",
        "safe_for": ["Low Risk", "Medium Risk"],
        "risky_for": ["High Risk"]
    },
    "witch hazel": {
        "icon": "🌿",
        "description": "A plant-based astringent that reduces oil and tightens pores.",
        "benefits": "Pore minimizing, oil control, mild antibacterial",
        "safe_for": ["Low Risk", "Medium Risk"],
        "risky_for": ["High Risk"]  # can be drying / irritating
    },
    "azelaic acid": {
        "icon": "🌸",
        "description": "Effective for rosacea, hyperpigmentation, and acne — gentle yet potent.",
        "benefits": "Brightening, anti-acne, rosacea treatment",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "water": {
        "icon": "💦",
        "description": "Purified water forms the base of most skincare formulations.",
        "benefits": "Hydration base, solvent for active ingredients",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "aqua": {
        "icon": "💦",
        "description": "INCI name for water — the universal solvent in skincare formulas.",
        "benefits": "Hydration, formula base",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "sodium hyaluronate": {
        "icon": "🫗",
        "description": "Salt form of hyaluronic acid — smaller molecule, penetrates deeper layers.",
        "benefits": "Deep hydration, plumping, barrier support",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "allantoin": {
        "icon": "🌼",
        "description": "A soothing compound that promotes cell renewal and calms irritation.",
        "benefits": "Skin softening, soothing, healing",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "ferulic acid": {
        "icon": "🌾",
        "description": "A plant-based antioxidant that enhances the stability and efficacy of Vitamin C and E.",
        "benefits": "Antioxidant booster, anti-aging, UV protection synergy",
        "safe_for": ["Low Risk", "Medium Risk"],
        "risky_for": []
    },
    "panthenol": {
        "icon": "🌟",
        "description": "Pro-vitamin B5 that hydrates, heals, and soothes skin — widely tolerated.",
        "benefits": "Wound healing, hydration, anti-inflammatory",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "collagen": {
        "icon": "🦴",
        "description": "Topical collagen provides surface hydration though it cannot penetrate to replace dermal collagen.",
        "benefits": "Surface hydration, skin feel improvement",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
    "zinc pca": {
        "icon": "⚗️",
        "description": "Combines zinc's antimicrobial properties with PCA's humectant action for oily skin.",
        "benefits": "Sebum control, anti-acne, pore minimizing",
        "safe_for": ["Low Risk", "Medium Risk", "High Risk"],
        "risky_for": []
    },
}

DEFAULT_INFO = {
    "icon": "🧴",
    "description": "A skincare ingredient included in this formulation.",
    "benefits": "Part of the product's formula. Check with a dermatologist for specific skin concerns.",
    "safe_for": ["Low Risk", "Medium Risk"],
    "risky_for": []
}


def get_ingredient_info(name: str) -> dict:
    """Return ingredient information, using DB or default."""
    key = name.lower().strip()
    # Exact match
    if key in INGREDIENT_DB:
        return INGREDIENT_DB[key]
    # Partial match
    for db_key, info in INGREDIENT_DB.items():
        if db_key in key or key in db_key:
            return info
    return DEFAULT_INFO


def analyze_compatibility(ingredient_name: str, user_risk: str) -> str:
    """
    Returns 'Safe', 'Risky', or 'Neutral' for an ingredient given user's skin risk level.
    """
    info = get_ingredient_info(ingredient_name)

    if user_risk in info.get("risky_for", []):
        return "Risky"
    elif user_risk in info.get("safe_for", []):
        return "Safe"
    else:
        return "Neutral"
