"""
Personalized skincare recommendation engine based on SHI score and history.
"""

def get_recommendations(latest_scan: dict, history: list) -> dict:
    shi = latest_scan.get("shi", 50)
    risk = latest_scan.get("risk", "Medium Risk")
    metrics = latest_scan.get("metrics", {})
    redness = metrics.get("redness", 30)
    texture = metrics.get("texture", 30)
    acne = metrics.get("acne", 20)

    # Trend
    if len(history) >= 2:
        trend = history[-1]["shi"] - history[-2]["shi"]
    else:
        trend = 0

    hero = _get_hero_message(shi, risk, redness, acne, trend)
    recommended = _get_recommended(shi, risk, redness, texture, acne)
    avoid = _get_avoid(shi, risk, redness, acne)
    product_types = _get_product_types(shi, risk, redness, texture, acne)
    routine = _get_routine(shi, risk, redness, acne)

    return {
        "hero": hero,
        "recommended": recommended,
        "avoid": avoid,
        "product_types": product_types,
        "routine": routine
    }


def _get_hero_message(shi, risk, redness, acne, trend):
    if trend > 5:
        return f"✨ Great progress! Your SHI improved by {trend} points. Keep up your current routine — it's clearly working."
    elif trend < -5:
        return f"⚠️ Your skin needs some extra care this week. Let's adjust your routine to help it recover."
    elif shi >= 70:
        return "🌸 Your skin is in excellent health! Focus on maintenance and sun protection to sustain your results."
    elif shi >= 40:
        if redness > 40:
            return "💧 Your skin looks slightly stressed. Prioritize calming and hydrating ingredients this week."
        elif acne > 30:
            return "🔬 Your pores need some attention. A gentle salicylic acid toner and non-comedogenic moisturizer can help."
        return "🌿 Your skin is on its way to better health. Consistency with a gentle routine will show results within weeks."
    else:
        return "🌱 Your skin needs gentle, focused care right now. Strip back to basics — cleanse, moisturize, and protect."


def _get_recommended(shi, risk, redness, texture, acne):
    recs = []

    # Always recommend Hyaluronic Acid
    recs.append({
        "icon": "💧",
        "name": "Hyaluronic Acid",
        "reason": "Boosts hydration at all skin depths without clogging pores — suitable for every skin condition."
    })
    recs.append({
        "icon": "🛡️",
        "name": "Ceramides",
        "reason": "Repair and reinforce the skin barrier, reducing sensitivity and moisture loss."
    })

    if redness > 35:
        recs.append({
            "icon": "🌱",
            "name": "Centella Asiatica",
            "reason": "Clinically shown to calm redness, reduce inflammation, and soothe irritated skin."
        })
        recs.append({
            "icon": "🌿",
            "name": "Niacinamide (5-10%)",
            "reason": "Reduces redness and hyperpigmentation while strengthening the skin barrier."
        })

    if acne > 25:
        recs.append({
            "icon": "⚗️",
            "name": "Zinc PCA",
            "reason": "Controls excess sebum production and has antimicrobial properties for acne-prone skin."
        })
        if risk != "High Risk":
            recs.append({
                "icon": "🔬",
                "name": "Salicylic Acid (0.5-2%)",
                "reason": "Gently exfoliates inside pores to prevent blackheads and reduce acne breakouts."
            })

    if texture > 30:
        recs.append({
            "icon": "🥛",
            "name": "Lactic Acid (5-10%)",
            "reason": "Gently resurfaces skin texture while hydrating — less irritating than glycolic acid."
        })

    if shi >= 70:
        recs.append({
            "icon": "⚡",
            "name": "Retinol (0.025-0.1%)",
            "reason": "Start low and slow with retinol to enhance cell turnover and prevent future skin aging."
        })

    recs.append({
        "icon": "☀️",
        "name": "Mineral SPF 30-50",
        "reason": "Sun protection is the single most effective anti-aging and skin health measure — non-negotiable."
    })

    return recs[:6]


def _get_avoid(shi, risk, redness, acne):
    avoid = []

    if redness > 40 or risk == "High Risk":
        avoid.append({
            "icon": "🚫",
            "name": "High-Concentration AHAs/BHAs",
            "reason": "Glycolic or salicylic acid above 5% can over-exfoliate and worsen irritation and redness."
        })
        avoid.append({
            "icon": "🌶️",
            "name": "Alcohol-based Toners",
            "reason": "Denatured alcohol strips the skin barrier and worsens redness and dryness."
        })
        avoid.append({
            "icon": "⚡",
            "name": "Retinoids (initially)",
            "reason": "Retinol and tretinoin can irritate compromised skin. Introduce only after skin stabilizes."
        })

    if acne > 30:
        avoid.append({
            "icon": "🧈",
            "name": "Heavy Oils (coconut, olive)",
            "reason": "Comedogenic oils can clog pores and worsen breakouts. Opt for squalane or rosehip instead."
        })
        avoid.append({
            "icon": "💄",
            "name": "Heavy Silicone-based Makeup",
            "reason": "Silicone-heavy foundations can trap bacteria in pores and aggravate acne."
        })

    avoid.append({
        "icon": "🧼",
        "name": "Sulfate-based Cleansers",
        "reason": "SLS and SLES strip natural oils and disrupt the skin's pH, worsening almost all skin conditions."
    })
    avoid.append({
        "icon": "🌸",
        "name": "Fragrance in Skincare",
        "reason": "Synthetic fragrance is a top skin sensitizer and can trigger allergic reactions and inflammation."
    })

    return avoid[:5]


def _get_product_types(shi, risk, redness, texture, acne):
    types = [
        {
            "icon": "🧴",
            "name": "Gentle Cleanser",
            "tip": "Use a pH-balanced, sulfate-free cleanser morning and night"
        },
        {
            "icon": "💧",
            "name": "Hydrating Serum",
            "tip": "Layer a HA serum on damp skin before moisturizer for maximum absorption"
        },
        {
            "icon": "🫧",
            "name": "Barrier Moisturizer",
            "tip": "Look for ceramide + peptide formulas to lock in hydration"
        },
        {
            "icon": "☀️",
            "name": "Sunscreen SPF 50",
            "tip": "Apply every morning as the last step — reapply every 2 hours outdoors"
        },
    ]

    if acne > 25:
        types.append({
            "icon": "🔬",
            "name": "BHA Exfoliant",
            "tip": "Use 2-3x per week at night to keep pores clear"
        })
    if redness > 35:
        types.append({
            "icon": "🌱",
            "name": "Calming Toner/Essence",
            "tip": "Centella or green tea essence applied after cleansing reduces reactivity"
        })
    if texture > 30:
        types.append({
            "icon": "✨",
            "name": "AHA Exfoliant",
            "tip": "Lactic acid 5-10% used 1-2x per week smooths and brightens texture"
        })

    return types


def _get_routine(shi, risk, redness, acne):
    routine = [
        {"icon": "🌅", "step": "AM Cleanser",        "product": "Gentle, pH-balanced face wash",           "time": "Morning"},
        {"icon": "💧", "step": "AM Serum",            "product": "Niacinamide or Hyaluronic Acid serum",    "time": "Morning"},
        {"icon": "🫧", "step": "AM Moisturizer",      "product": "Lightweight ceramide moisturizer",        "time": "Morning"},
        {"icon": "☀️", "step": "AM Sunscreen",        "product": "Mineral SPF 50 broad spectrum",           "time": "Morning"},
        {"icon": "🌙", "step": "PM Cleanser",         "product": "Double cleanse (oil then gentle wash)",   "time": "Evening"},
        {"icon": "🔬", "step": "PM Treatment",        "product": "BHA toner (if acne) or AHA (if texture)", "time": "Evening"},
        {"icon": "🌿", "step": "PM Calming Serum",    "product": "Centella or Panthenol serum",              "time": "Evening"},
        {"icon": "🛡️", "step": "PM Moisturizer",     "product": "Rich ceramide + peptide cream",           "time": "Evening"},
    ]

    if shi >= 70:
        routine.insert(5, {
            "icon": "⚡", "step": "PM Retinol", "product": "Retinol 0.025-0.05% (start 2x/week)", "time": "Evening"
        })

    return routine
