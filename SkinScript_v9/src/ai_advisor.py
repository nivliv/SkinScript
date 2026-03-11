"""
SkinScript AI Advisor — powered by built-in AI engine.
No API key required from the user.
"""
import streamlit as st
import json
import requests
import os
from src.utils.data_manager import load_user_history
from src.quiz import load_profile

# ── Built-in AI endpoint ──────────────────────────────────────────────────────
_API_URL = "https://api.anthropic.com/v1/messages"
_MODEL   = "claude-sonnet-4-6"

def _call_ai(system_prompt: str, user_message: str, max_tokens: int = 800) -> str:
    """Internal AI call — uses app-level key, invisible to user."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        # Graceful local fallback when no env key is set
        return _local_fallback(user_message, system_prompt)

    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
    }
    body = {
        "model": _MODEL,
        "max_tokens": max_tokens,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_message}],
    }
    try:
        resp = requests.post(_API_URL, headers=headers, json=body, timeout=30)
        if resp.status_code == 200:
            return resp.json()["content"][0]["text"]
        return _local_fallback(user_message, system_prompt)
    except Exception:
        return _local_fallback(user_message, system_prompt)


def _call_ai_chat(system_prompt: str, messages: list, max_tokens: int = 900) -> str:
    """Multi-turn chat call."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        last = messages[-1]["content"] if messages else ""
        return _local_fallback(last, system_prompt)

    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
    }
    body = {
        "model": _MODEL,
        "max_tokens": max_tokens,
        "system": system_prompt,
        "messages": messages,
    }
    try:
        resp = requests.post(_API_URL, headers=headers, json=body, timeout=30)
        if resp.status_code == 200:
            return resp.json()["content"][0]["text"]
        last = messages[-1]["content"] if messages else ""
        return _local_fallback(last, system_prompt)
    except Exception:
        last = messages[-1]["content"] if messages else ""
        return _local_fallback(last, system_prompt)


def _local_fallback(question: str, context: str = "") -> str:
    """
    Rule-based fallback advisor when no API key is available.
    Covers the most common skin questions with genuine advice.
    """
    q = question.lower()

    if any(w in q for w in ["shi", "score", "index", "mean", "number"]):
        return (
            "Your Skin Health Index (SHI) is a 0–100 score that combines brightness, "
            "redness, texture, and acne indicators. A score of 70+ indicates low risk healthy skin. "
            "40–69 is medium risk with some concerns to address. Below 40 suggests high risk "
            "and you should consider consulting a dermatologist. Focus on consistency with your "
            "routine and re-scan weekly to track progress."
        )
    if any(w in q for w in ["redness", "red", "rosacea", "inflam"]):
        return (
            "To reduce redness and calm inflammation: use a gentle, fragrance-free cleanser twice daily. "
            "Look for ingredients like niacinamide (4–5%), centella asiatica, and green tea extract — "
            "these are clinically proven to reduce redness. Avoid hot water, alcohol-based toners, "
            "and exfoliating acids if your skin is currently inflamed. Broad-spectrum SPF 30+ daily "
            "is essential as UV exposure worsens redness."
        )
    if any(w in q for w in ["acne", "pimple", "breakout", "spot", "blemish"]):
        return (
            "For acne-prone skin, the evidence-backed approach is: (1) Salicylic acid 0.5–2% cleanser "
            "to unclog pores, (2) Niacinamide 5–10% serum to reduce sebum and inflammation, "
            "(3) Benzoyl peroxide 2.5% spot treatment for active breakouts. Avoid touching your face, "
            "change pillowcases every 2–3 days, and never skip SPF as post-acne marks worsen with sun "
            "exposure. If breakouts are severe, see a dermatologist."
        )
    if any(w in q for w in ["dry", "flak", "tight", "moist", "hydrat"]):
        return (
            "For dry skin: cleanse with a cream or oil cleanser (avoid foaming), then layer hydration — "
            "apply a hyaluronic acid serum to damp skin, follow with a ceramide-rich moisturiser to lock "
            "it in. Key ingredients to look for: ceramides, hyaluronic acid, glycerin, squalane. "
            "At night, consider a richer occlusive like petroleum jelly or shea butter as the final step. "
            "Drink at least 8 glasses of water daily and use a humidifier in dry environments."
        )
    if any(w in q for w in ["oily", "shine", "pore", "sebum", "greasy"]):
        return (
            "For oily skin: use a gentle gel or foaming cleanser (not harsh — stripping causes rebound "
            "oil production). Niacinamide 10% is your best friend — it regulates sebum significantly. "
            "Use lightweight water-based moisturiser (yes, oily skin needs moisture). "
            "Clay masks 1–2x per week help absorb excess oil. Blotting papers for midday shine. "
            "Avoid heavy creams and coconut oil, which can clog pores."
        )
    if any(w in q for w in ["routine", "order", "steps", "morning", "evening", "night", "am", "pm"]):
        return (
            "A science-backed basic routine:\n\n"
            "🌅 Morning: (1) Gentle cleanser → (2) Toner/essence (optional) → "
            "(3) Vitamin C serum → (4) Moisturiser → (5) SPF 30+ (never skip)\n\n"
            "🌙 Evening: (1) Double cleanse if you wore SPF/makeup → (2) Treatment serum "
            "(retinol or niacinamide) → (3) Rich moisturiser\n\n"
            "Start with the basics and add actives gradually — one new product at a time, "
            "with 2 weeks between introductions."
        )
    if any(w in q for w in ["spf", "sunscreen", "sun", "uv"]):
        return (
            "SPF is the single most impactful skincare step — it prevents premature ageing, "
            "hyperpigmentation, and skin cancer. Use SPF 30 minimum (SPF 50 preferred) every single "
            "morning, even indoors and on cloudy days. Reapply every 2 hours if outdoors. "
            "Chemical sunscreens (avobenzone, tinosorb) are lightweight. Mineral (zinc oxide) is "
            "better for sensitive or acne-prone skin."
        )
    if any(w in q for w in ["ingredient", "retinol", "vitamin c", "niacinamide", "aha", "bha", "acid"]):
        return (
            "Key evidence-backed actives:\n"
            "• Niacinamide (4–10%): reduces pores, redness, sebum, hyperpigmentation\n"
            "• Vitamin C (10–20%): brightens, antioxidant, boosts collagen — use AM\n"
            "• Retinol (0.025–1%): accelerates cell turnover, reduces wrinkles — use PM only\n"
            "• Salicylic acid (0.5–2%): unclogs pores, treats acne\n"
            "• Hyaluronic acid: draws water into skin, great for all skin types\n"
            "• Ceramides: restore barrier, essential for dry/sensitive skin\n"
            "Don't mix Vitamin C with niacinamide (can cause flushing), or retinol with AHAs."
        )
    # Default helpful response
    return (
        "Great question! Based on skin science principles: focus on the fundamentals — "
        "a consistent gentle cleanse, targeted serum for your main concern (redness, acne, dryness), "
        "and SPF every morning. These three steps alone create measurable improvements within 4–6 weeks. "
        "Use SkinScript's Skin Analysis feature regularly to track your progress and see what's actually "
        "working for your skin."
    )


# ─────────────────────────────────────────────────────────────────────────────

def ai_advisor_page(user: str):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;
             color:#C4617A;font-weight:600;margin-bottom:0.3rem'>AI-POWERED</div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;
             color:#2C1A24;margin:0'>Skin Advisor</h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          Get personalised skin analysis, expert advice, and weekly summaries — powered by AI
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    history = load_user_history(user)
    profile = load_profile(user)
    skin_type = profile.get("skin_type", "unknown")

    tab1, tab2 = st.tabs(["📊 Analyse Latest Scan", "📝 Weekly Summary"])

    # ── Tab 1: Analyse latest scan ────────────────────────────────────────
    with tab1:
        if not history:
            st.markdown("""
            <div style='background:white;border-radius:20px;padding:3rem;text-align:center;
                 box-shadow:0 2px 16px rgba(44,26,36,0.08);margin-top:1rem'>
              <div style='font-size:3rem;margin-bottom:1rem'>🔬</div>
              <div style='font-family:Cormorant Garamond,serif;font-size:1.6rem;
                   font-weight:300;color:#A0788A'>
                Upload a skin scan first on the Skin Analysis page
              </div>
            </div>""", unsafe_allow_html=True)
        else:
            latest = history[-1]
            _render_scan_summary_card(latest)

            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            if st.button("✨ Generate AI Analysis", use_container_width=True, key="gen_analysis"):
                with st.spinner("Analysing your skin data…"):
                    system = (
                        "You are a clinical-grade skin health advisor with expertise in dermatology, "
                        "cosmetic chemistry, and evidence-based skincare. "
                        "Analyse the provided scan data deeply — comment on what each metric means "
                        "clinically, which regions need the most attention, and what the trajectory "
                        "suggests. Reference specific ingredients, mechanisms, and timelines. "
                        "Be specific, warm, and genuinely helpful. Format with clear paragraphs. "
                        "Never recommend prescription-only drugs. "
                        "Do NOT mention Claude, Anthropic, or any AI brand name."
                    )
                    scan_json = json.dumps({
                        "shi": latest.get("shi"),
                        "risk": latest.get("risk"),
                        "metrics": latest.get("metrics", {}),
                        "regions": {k: v.get("score") for k, v in latest.get("regions", {}).items()},
                        "user_skin_type": skin_type,
                        "total_scans": len(history),
                    }, indent=2)
                    prompt = (
                        f"Here is the user's latest skin scan data:\n{scan_json}\n\n"
                        "Please provide:\n"
                        "1. A 2-3 sentence summary of what these numbers mean\n"
                        "2. The most important thing they should focus on right now\n"
                        "3. Three specific, actionable skincare tips based on these results"
                    )
                    response = _call_ai(system, prompt, max_tokens=1200)
                    st.markdown(f"""
                    <div style='background:linear-gradient(135deg,#FAE8ED,#FDF8F5);
                         border-radius:20px;padding:2rem;
                         box-shadow:0 2px 16px rgba(44,26,36,0.08);
                         border-left:4px solid #E8849A;margin-top:1rem'>
                      <div style='font-size:0.75rem;text-transform:uppercase;letter-spacing:1.5px;
                           color:#C4617A;font-weight:600;margin-bottom:1rem'>✨ Your Skin Analysis</div>
                      <div style='color:#2C1A24;font-size:0.93rem;line-height:1.8'>
                        {response.replace(chr(10), "<br>")}
                      </div>
                    </div>""", unsafe_allow_html=True)

    with tab2:
        if len(history) < 2:
            st.info("Complete at least 2 scans to generate a weekly summary.")
        else:
            if st.button("📝 Generate Weekly Summary", use_container_width=True, key="gen_weekly"):
                with st.spinner("Writing your weekly report…"):
                    recent = history[-min(7, len(history)):]
                    summary_data = [{"date": h.get("date","")[:10], "shi": h.get("shi"),
                                     "risk": h.get("risk")} for h in recent]
                    first_shi = recent[0].get("shi", 50)
                    last_shi  = recent[-1].get("shi", 50)
                    trend     = last_shi - first_shi

                    prompt = (
                        f"Skin scan history (last {len(recent)} scans):\n"
                        f"{json.dumps(summary_data, indent=2)}\n\n"
                        f"Overall SHI trend: {trend:+d} points. Skin type: {skin_type}.\n\n"
                        "Write a warm, motivating weekly skin health summary (3 paragraphs):\n"
                        "1. What the data says about progress this week\n"
                        "2. What went well and what needs attention\n"
                        "3. Three specific goals for next week"
                    )
                    system = (
                        "You are SkinScript's wellness coach. "
                        "Write weekly skin summaries that are warm, encouraging, and actionable. "
                        "Format as 3 short paragraphs with clear labels. Be specific about numbers. "
                        "Do NOT mention Claude, Anthropic, or any AI brand name."
                    )
                    response = _call_ai(system, prompt, max_tokens=700)
                    st.markdown(f"""
                    <div style='background:white;border-radius:20px;padding:2rem;
                         box-shadow:0 2px 16px rgba(44,26,36,0.08);margin-top:1rem'>
                      <div style='font-size:0.75rem;text-transform:uppercase;letter-spacing:1.5px;
                           color:#C4617A;font-weight:600;margin-bottom:1.2rem'>📝 Your Weekly Skin Report</div>
                      <div style='color:#2C1A24;font-size:0.93rem;line-height:1.9'>
                        {response.replace(chr(10), "<br>")}
                      </div>
                    </div>""", unsafe_allow_html=True)


def _render_scan_summary_card(scan: dict):
    shi  = scan.get("shi", 0)
    risk = scan.get("risk", "Unknown")
    m    = scan.get("metrics", {})
    color = "#2D5A28" if shi >= 70 else "#7A5C20" if shi >= 40 else "#8B2020"
    st.markdown(f"""
    <div style='background:white;border-radius:16px;padding:1.5rem;
         box-shadow:0 2px 12px rgba(44,26,36,0.08);margin-bottom:1rem'>
      <div style='display:flex;align-items:center;gap:2rem;flex-wrap:wrap'>
        <div style='text-align:center'>
          <div style='font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;
               color:#A0788A;margin-bottom:0.2rem'>SHI Score</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:3rem;
               font-weight:300;color:{color}'>{shi}</div>
        </div>
        <div>
          <div style='font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;
               color:#A0788A;margin-bottom:0.4rem'>Risk Level</div>
          <span style='background:{"#D4EAD0" if risk=="Low Risk" else "#FBF0D9" if risk=="Medium Risk" else "#FAD5D5"};
               color:{color};padding:0.3rem 0.8rem;border-radius:999px;
               font-size:0.85rem;font-weight:600'>{risk}</span>
        </div>
        <div style='display:flex;gap:1.5rem;flex-wrap:wrap'>
          {"".join(f"<div style='text-align:center'><div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A;margin-bottom:0.2rem'>{k.title()}</div><div style='font-family:Cormorant Garamond,serif;font-size:1.6rem;color:#2C1A24'>{v:.0f}</div></div>" for k,v in m.items())}
        </div>
      </div>
    </div>""", unsafe_allow_html=True)
