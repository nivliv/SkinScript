import streamlit as st
from src.utils.ingredient_db import get_ingredient_info, analyze_compatibility
from src.utils.data_manager import load_user_history

PRESETS = {
    "The Ordinary Niacinamide 10%": "Water, Niacinamide, Zinc PCA, Glycerin, Pentylene Glycol, Dimethicone, Tamarindus Indica Seed Gum, Xanthan Gum, Isoceteth-20, Phenoxyethanol, Tocopherol",
    "CeraVe Moisturizing Cream":    "Water, Glycerin, Behentrimonium Methosulfate, Cetearyl Alcohol, Ceramide NP, Ceramide AP, Ceramide EOP, Cholesterol, Dimethicone, Hyaluronic Acid, Carbomer, Sodium Lauroyl Lactylate, Tocopherol, Phenoxyethanol",
    "Salicylic Acid Cleanser":      "Water, Salicylic Acid, Glycerin, Sodium Lauryl Sulfate, Cocamidopropyl Betaine, Allantoin, Aloe Vera, Zinc, Panthenol, Phenoxyethanol",
    "Vitamin C Serum":              "Water, Ascorbic Acid, Glycerin, Ferulic Acid, Tocopherol, Sodium Hyaluronate, Niacinamide, Panthenol, Allantoin, Phenoxyethanol",
    "Retinol Night Cream":          "Water, Retinol, Squalane, Ceramide NP, Peptide, Glycerin, Dimethicone, Tocopherol, Centella Asiatica, Allantoin, Carbomer, Phenoxyethanol",
    "SPF50 Sunscreen":              "Water, Zinc Oxide, Titanium Dioxide, Glycerin, Dimethicone, Niacinamide, Tocopherol, Aloe Vera, Hyaluronic Acid, Allantoin, Phenoxyethanol",
}

def scanner_page(user):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>Product Intelligence</div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>Product Scanner</h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>Paste or select any skincare product's ingredients to decode and check skin compatibility</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("""
        <div style='background:white;border-radius:20px;padding:1.8rem;box-shadow:0 2px 16px rgba(44,26,36,0.08)'>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.4rem;color:#2C1A24;margin-bottom:1rem'>Enter Ingredients</div>
          <div style='font-size:0.8rem;font-weight:600;text-transform:uppercase;letter-spacing:1px;color:#A0788A;margin-bottom:0.5rem'>Quick Load a Product</div>
        """, unsafe_allow_html=True)

        preset_choice = st.selectbox("", ["— select a preset —"] + list(PRESETS.keys()), label_visibility="collapsed")
        default_text = PRESETS[preset_choice] if preset_choice != "— select a preset —" else ""

        st.markdown("<div style='margin-top:1rem;font-size:0.8rem;font-weight:600;text-transform:uppercase;letter-spacing:1px;color:#A0788A;margin-bottom:0.5rem'>Or paste ingredients manually</div>", unsafe_allow_html=True)

        manual_text = st.text_area("Ingredient list", value=default_text,
            placeholder="e.g. Water, Niacinamide, Salicylic Acid, Glycerin, ...",
            height=180, label_visibility="collapsed")

        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        if manual_text.strip():
            parts = [p.strip() for p in manual_text.replace("\n", ",").split(",") if p.strip()]
            ingredients = [p for p in parts if len(p) >= 2][:40]

            history = load_user_history(user)
            user_risk = history[-1].get("risk", "Medium Risk") if history else "Medium Risk"

            st.markdown(f"""
            <div style='background:white;border-radius:16px;padding:1.2rem 1.5rem;
                 box-shadow:0 2px 12px rgba(44,26,36,0.08);margin-bottom:1.5rem;
                 display:flex;align-items:center;gap:1rem'>
              <div style='background:linear-gradient(135deg,#F2B5C0,#C4617A);border-radius:12px;
                   padding:0.5rem 1rem;color:white;font-weight:600;font-size:0.9rem'>{len(ingredients)} ingredients</div>
              <div style='color:#6B4A58;font-size:0.9rem'>Checking against: <b>{user_risk}</b></div>
            </div>
            """, unsafe_allow_html=True)

            safe_list    = [i for i in ingredients if analyze_compatibility(i, user_risk) == "Safe"]
            risky_list   = [i for i in ingredients if analyze_compatibility(i, user_risk) == "Risky"]
            neutral_list = [i for i in ingredients if analyze_compatibility(i, user_risk) == "Neutral"]

            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f"""<div style='background:#D4EAD0;border-radius:16px;padding:1.2rem;text-align:center;margin-bottom:1rem'>
                  <div style='font-size:1.8rem'>✅</div>
                  <div style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2D5A28'>{len(safe_list)}</div>
                  <div style='font-size:0.82rem;color:#3A6B35;font-weight:600'>Safe for You</div></div>""", unsafe_allow_html=True)
            with c2:
                st.markdown(f"""<div style='background:#EDE8FA;border-radius:16px;padding:1.2rem;text-align:center;margin-bottom:1rem'>
                  <div style='font-size:1.8rem'>⚪</div>
                  <div style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#4A3A7A'>{len(neutral_list)}</div>
                  <div style='font-size:0.82rem;color:#4A3A7A;font-weight:600'>Neutral</div></div>""", unsafe_allow_html=True)
            with c3:
                st.markdown(f"""<div style='background:#FAD5D5;border-radius:16px;padding:1.2rem;text-align:center;margin-bottom:1rem'>
                  <div style='font-size:1.8rem'>⚠️</div>
                  <div style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#8B2020'>{len(risky_list)}</div>
                  <div style='font-size:0.82rem;color:#8B2020;font-weight:600'>Risky for You</div></div>""", unsafe_allow_html=True)

            if risky_list:
                st.markdown(f"""
                <div style='background:#FAD5D5;border-left:4px solid #C4617A;border-radius:14px;
                     padding:1rem 1.4rem;margin-bottom:1.2rem;font-size:0.88rem;color:#8B2020'>
                  <b>⚠️ Watch out:</b> These may irritate your skin ({user_risk}):<br><b>{", ".join(risky_list)}</b>
                </div>""", unsafe_allow_html=True)

            st.markdown("<div class='section-title'>Ingredient Flashcards</div>", unsafe_allow_html=True)

            for i in range(0, len(ingredients), 3):
                cols = st.columns(3)
                for j in range(3):
                    idx = i + j
                    if idx < len(ingredients):
                        ing_name = ingredients[idx]
                        info = get_ingredient_info(ing_name)
                        compat = analyze_compatibility(ing_name, user_risk)
                        badge_class = "safe-badge" if compat == "Safe" else "risky-badge" if compat == "Risky" else "neutral-badge"
                        badge_icon  = "✅" if compat == "Safe" else "⚠️" if compat == "Risky" else "⚪"
                        with cols[j]:
                            st.markdown(f"""
                            <div class='flashcard' style='margin-bottom:1rem;min-height:180px'>
                              <div style='display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:0.5rem'>
                                <div style='font-size:2rem'>{info["icon"]}</div>
                                <span class='{badge_class}'>{badge_icon} {compat}</span>
                              </div>
                              <div class='ing-name'>{ing_name}</div>
                              <div class='ing-desc'>{info["description"]}</div>
                              <div style='margin-top:0.8rem;padding-top:0.8rem;border-top:1px solid #FAE8ED'>
                                <div style='font-size:0.72rem;font-weight:600;color:#A0788A;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:0.2rem'>Benefits</div>
                                <div style='font-size:0.78rem;color:#6B4A58'>{info["benefits"]}</div>
                              </div>
                            </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='background:white;border-radius:20px;padding:3rem;text-align:center;
                 box-shadow:0 2px 16px rgba(44,26,36,0.08);min-height:400px;
                 display:flex;flex-direction:column;align-items:center;justify-content:center'>
              <div style='font-size:4rem;margin-bottom:1rem;opacity:0.4'>📦</div>
              <div style='font-family:Cormorant Garamond,serif;font-size:1.6rem;font-weight:300;color:#A0788A;margin-bottom:0.5rem'>Awaiting Ingredients</div>
              <div style='color:#C4B5C0;font-size:0.88rem;max-width:300px;line-height:1.6'>
                Select a preset product on the left or paste any ingredient list to get a full compatibility breakdown
              </div>
            </div>""", unsafe_allow_html=True)
