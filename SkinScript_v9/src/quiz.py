"""
Skin Type Quiz — onboarding flow that sets the user's skin profile
before their first image scan.  Results stored in data/<user>_profile.json.
"""
import streamlit as st
import json, os
from pathlib import Path

PROFILE_DIR = Path("data")

def load_profile(user: str) -> dict:
    PROFILE_DIR.mkdir(exist_ok=True)
    f = PROFILE_DIR / f"{user}_profile.json"
    if f.exists():
        with open(f) as fp:
            return json.load(fp)
    return {}

def save_profile(user: str, profile: dict):
    PROFILE_DIR.mkdir(exist_ok=True)
    with open(PROFILE_DIR / f"{user}_profile.json", "w") as fp:
        json.dump(profile, fp, indent=2)

# ── question bank ────────────────────────────────────────────────────────────
QUESTIONS = [
    {
        "id": "q1",
        "text": "How does your skin feel a few hours after washing your face?",
        "options": [
            ("Tight and dry — it feels like it needs moisturiser immediately", "dry"),
            ("Oily all over — shiny forehead, nose, cheeks", "oily"),
            ("Oily in the T-zone, normal or dry on cheeks", "combination"),
            ("Comfortable — not too oily or dry", "normal"),
            ("Tight, itchy, or sometimes red", "sensitive"),
        ],
    },
    {
        "id": "q2",
        "text": "How visible are your pores?",
        "options": [
            ("Almost invisible — my skin looks smooth", "dry"),
            ("Very visible, especially on nose and forehead", "oily"),
            ("Visible on T-zone, not much elsewhere", "combination"),
            ("Slightly visible but not a big concern", "normal"),
            ("Hard to tell — redness distracts from pores", "sensitive"),
        ],
    },
    {
        "id": "q3",
        "text": "How often do you get breakouts or pimples?",
        "options": [
            ("Rarely or never", "dry"),
            ("Frequently — especially forehead, nose, chin", "oily"),
            ("Occasionally on T-zone", "combination"),
            ("Sometimes, but not often", "normal"),
            ("My skin reacts to new products more than breakouts", "sensitive"),
        ],
    },
    {
        "id": "q4",
        "text": "How does your skin react to new skincare products?",
        "options": [
            ("It usually absorbs them well, feels nourished", "dry"),
            ("Sometimes breaks out or looks shinier", "oily"),
            ("Mixed — depends on the product", "combination"),
            ("Generally fine, mild reactions occasionally", "normal"),
            ("Often reacts — redness, stinging, or itching", "sensitive"),
        ],
    },
    {
        "id": "q5",
        "text": "What describes your biggest skin concern?",
        "options": [
            ("Dryness, flakiness, tight feeling", "dry"),
            ("Shine, large pores, breakouts", "oily"),
            ("Uneven texture — oily here, dry there", "combination"),
            ("Maintaining what I have — I'm mostly happy", "normal"),
            ("Redness, irritation, sensitivity to everything", "sensitive"),
        ],
    },
]

SKIN_TYPE_INFO = {
    "dry": {
        "label": "Dry Skin",
        "icon": "🌵",
        "color": "#F0C98A",
        "bg": "#FBF0D9",
        "text_color": "#7A5C20",
        "desc": "Your skin produces less sebum and tends to feel tight or flaky. It needs rich hydration and barrier-protecting ingredients.",
        "key_ingredients": ["Hyaluronic Acid", "Ceramides", "Squalane", "Glycerin", "Shea Butter"],
        "avoid": ["Alcohol-based toners", "Harsh exfoliants", "Foaming cleansers with SLS"],
        "routine_focus": "Hydration and barrier repair",
    },
    "oily": {
        "label": "Oily Skin",
        "icon": "💧",
        "color": "#A8C5A0",
        "bg": "#D4EAD0",
        "text_color": "#2D5A28",
        "desc": "Your skin produces excess sebum, leading to shine, enlarged pores, and frequent breakouts. Lightweight, non-comedogenic products work best.",
        "key_ingredients": ["Niacinamide", "Salicylic Acid", "Zinc PCA", "AHA/BHA", "Witch Hazel"],
        "avoid": ["Heavy oils", "Comedogenic ingredients", "Alcohol-free heavy creams"],
        "routine_focus": "Oil control and pore care",
    },
    "combination": {
        "label": "Combination Skin",
        "icon": "⚖️",
        "color": "#C4B5E8",
        "bg": "#EDE8FA",
        "text_color": "#4A3A7A",
        "desc": "Your T-zone (forehead, nose, chin) tends to be oily while cheeks may be normal or dry. Balancing products work best.",
        "key_ingredients": ["Niacinamide", "Hyaluronic Acid", "Lactic Acid", "Ceramides", "Lightweight Moisturizer"],
        "avoid": ["Heavy creams all over", "Harsh stripping cleansers"],
        "routine_focus": "Balance — lightweight hydration + targeted oil control",
    },
    "normal": {
        "label": "Normal Skin",
        "icon": "✨",
        "color": "#E8849A",
        "bg": "#FAE8ED",
        "text_color": "#C4617A",
        "desc": "Congratulations — your skin is well-balanced! Focus on maintenance, prevention, and protection.",
        "key_ingredients": ["SPF 50", "Antioxidants", "Light Hydration", "Retinol (preventive)"],
        "avoid": ["Over-exfoliating", "Skipping sunscreen"],
        "routine_focus": "Maintenance and anti-aging prevention",
    },
    "sensitive": {
        "label": "Sensitive Skin",
        "icon": "🌸",
        "color": "#F2B5C0",
        "bg": "#FAE8ED",
        "text_color": "#8B3A50",
        "desc": "Your skin reacts easily to products, weather, or stress. Gentle, fragrance-free, minimal-ingredient formulas are your best friends.",
        "key_ingredients": ["Centella Asiatica", "Allantoin", "Ceramides", "Panthenol", "Azelaic Acid"],
        "avoid": ["Fragrance", "Essential oils", "High % acids", "Retinol (start very slow)"],
        "routine_focus": "Calm, protect, and reduce reactivity",
    },
}


def quiz_page(user: str):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Onboarding
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Skin Type Quiz
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          5 quick questions to personalise your SkinScript experience
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    profile = load_profile(user)

    # If already completed, show result + option to retake
    if profile.get("skin_type") and not st.session_state.get("retake_quiz"):
        _show_result(user, profile)
        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        if st.button("🔄 Retake Quiz", use_container_width=False):
            st.session_state.retake_quiz = True
            st.rerun()
        return

    # ── Quiz form ────────────────────────────────────────────────────────
    if "quiz_answers" not in st.session_state:
        st.session_state.quiz_answers = {}

    answers = st.session_state.quiz_answers
    total   = len(QUESTIONS)

    progress = len(answers) / total
    st.markdown(f"""
    <div style='background:white;border-radius:16px;padding:1.2rem 1.5rem;
         box-shadow:0 2px 12px rgba(44,26,36,0.08);margin-bottom:1.5rem'>
      <div style='display:flex;justify-content:space-between;margin-bottom:0.5rem'>
        <span style='font-size:0.82rem;color:#A0788A'>Progress</span>
        <span style='font-size:0.82rem;font-weight:600;color:#C4617A'>{len(answers)}/{total} answered</span>
      </div>
      <div class='prog-bar-wrap'>
        <div class='prog-bar-fill' style='width:{progress*100:.0f}%'></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    for i, q in enumerate(QUESTIONS):
        qid  = q["id"]
        answered = qid in answers

        st.markdown(f"""
        <div style='background:{"#FAE8ED" if answered else "white"};border-radius:20px;
             padding:1.8rem;box-shadow:0 2px 12px rgba(44,26,36,0.08);margin-bottom:1.2rem;
             border-left:4px solid {"#E8849A" if answered else "#FAE8ED"}'>
          <div style='font-size:0.75rem;text-transform:uppercase;letter-spacing:1.5px;
               color:#A0788A;margin-bottom:0.5rem'>Question {i+1} of {total}</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.3rem;font-weight:400;
               color:#2C1A24;margin-bottom:1.2rem'>{q["text"]}</div>
        """, unsafe_allow_html=True)

        current_val = answers.get(qid, None)
        option_labels = [opt[0] for opt in q["options"]]
        option_vals   = [opt[1] for opt in q["options"]]

        selected_idx = option_vals.index(current_val) if current_val in option_vals else None
        selected_label = option_labels[selected_idx] if selected_idx is not None else None

        chosen = st.radio(
            f"q_{qid}",
            option_labels,
            index=selected_idx,
            key=f"radio_{qid}",
            label_visibility="collapsed"
        )

        if chosen:
            chosen_val = option_vals[option_labels.index(chosen)]
            answers[qid] = chosen_val

        st.markdown("</div>", unsafe_allow_html=True)

    st.session_state.quiz_answers = answers

    all_answered = len(answers) == total
    if all_answered:
        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        if st.button("🌸 See My Skin Type Results →", use_container_width=True):
            skin_type = _calculate_skin_type(answers)
            profile = {
                "skin_type": skin_type,
                "answers": answers,
                "completed_at": __import__("datetime").datetime.now().isoformat(),
            }
            save_profile(user, profile)
            st.session_state.retake_quiz = False
            st.rerun()
    else:
        remaining = total - len(answers)
        st.markdown(f"""
        <div style='text-align:center;color:#A0788A;font-size:0.88rem;padding:1rem'>
          Answer {remaining} more question{"s" if remaining > 1 else ""} to see your result
        </div>""", unsafe_allow_html=True)


def _calculate_skin_type(answers: dict) -> str:
    from collections import Counter
    counts = Counter(answers.values())
    return counts.most_common(1)[0][0]


def _show_result(user: str, profile: dict):
    skin_type = profile.get("skin_type", "normal")
    info = SKIN_TYPE_INFO.get(skin_type, SKIN_TYPE_INFO["normal"])

    st.markdown(f"""
    <div style='background:linear-gradient(135deg,{info["bg"]},{info["bg"]});
         border-radius:24px;padding:2.5rem;text-align:center;
         box-shadow:0 4px 24px rgba(196,97,122,0.12);margin-bottom:2rem'>
      <div style='font-size:4rem;margin-bottom:0.5rem'>{info["icon"]}</div>
      <div style='font-size:0.78rem;text-transform:uppercase;letter-spacing:2px;
           color:{info["text_color"]};margin-bottom:0.3rem'>Your Skin Type</div>
      <div style='font-family:Cormorant Garamond,serif;font-size:3rem;font-weight:300;
           color:{info["text_color"]};margin-bottom:0.8rem'>{info["label"]}</div>
      <div style='color:{info["text_color"]};font-size:0.92rem;max-width:520px;
           margin:0 auto;line-height:1.7;opacity:0.9'>{info["desc"]}</div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div style='background:white;border-radius:16px;padding:1.4rem;
             box-shadow:0 2px 12px rgba(44,26,36,0.08);height:100%'>
          <div style='font-size:0.75rem;text-transform:uppercase;letter-spacing:1px;
               color:#A0788A;margin-bottom:0.8rem;font-weight:600'>✅ Key Ingredients</div>
          {''.join(f"<div style='background:{info['bg']};border-radius:8px;padding:0.4rem 0.8rem;margin:0.3rem 0;font-size:0.83rem;color:{info['text_color']}'>{ing}</div>" for ing in info['key_ingredients'])}
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div style='background:white;border-radius:16px;padding:1.4rem;
             box-shadow:0 2px 12px rgba(44,26,36,0.08);height:100%'>
          <div style='font-size:0.75rem;text-transform:uppercase;letter-spacing:1px;
               color:#A0788A;margin-bottom:0.8rem;font-weight:600'>🚫 Avoid</div>
          {''.join(f"<div style='background:#FAD5D5;border-radius:8px;padding:0.4rem 0.8rem;margin:0.3rem 0;font-size:0.83rem;color:#8B2020'>{item}</div>" for item in info['avoid'])}
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div style='background:white;border-radius:16px;padding:1.4rem;
             box-shadow:0 2px 12px rgba(44,26,36,0.08);height:100%'>
          <div style='font-size:0.75rem;text-transform:uppercase;letter-spacing:1px;
               color:#A0788A;margin-bottom:0.8rem;font-weight:600'>🎯 Routine Focus</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.3rem;
               color:#2C1A24;line-height:1.5'>{info["routine_focus"]}</div>
          <div style='margin-top:1rem;font-size:0.82rem;color:#A0788A;line-height:1.6'>
            Your recommendations and compatibility checks are now tailored to your <b>{info["label"]}</b> profile.
          </div>
        </div>""", unsafe_allow_html=True)
