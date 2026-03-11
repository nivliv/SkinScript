"""
Ingredient Search — look up any skincare ingredient from the full database.
"""
import streamlit as st
from src.utils.ingredient_db import INGREDIENT_DB, DEFAULT_INFO, get_ingredient_info, analyze_compatibility
from src.utils.data_manager import load_user_history

# Extended alias map so partial names still match
ALIASES = {
    "vit c": "vitamin c", "vitamin c": "vitamin c", "ascorbic": "ascorbic acid",
    "ha":    "hyaluronic acid", "sodium ha": "sodium hyaluronate",
    "bha":   "salicylic acid",  "aha": "lactic acid",
    "vit e": "tocopherol",      "niacinamide": "niacinamide",
    "b3":    "niacinamide",     "b5": "panthenol",
    "cica":  "centella asiatica", "centella": "centella asiatica",
    "ret":   "retinol",
}

def ingredient_search_page(user: str):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Ingredient Intelligence
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Ingredient Search
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          Look up any skincare ingredient — get full profile, benefits, and your skin compatibility
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    history   = load_user_history(user)
    user_risk = history[-1].get("risk", "Medium Risk") if history else "Medium Risk"

    # Search box
    col1, col2 = st.columns([3, 1])
    with col1:
        query = st.text_input("🔍 Search ingredient",
                               placeholder="e.g. Niacinamide, Retinol, Hyaluronic Acid, Ceramide...",
                               label_visibility="collapsed")
    with col2:
        st.markdown(f"""
        <div style='background:white;border-radius:12px;padding:0.55rem 1rem;
             box-shadow:0 2px 8px rgba(44,26,36,0.08);font-size:0.85rem;color:#6B4A58;margin-top:0px'>
          Your skin: <b>{user_risk}</b>
        </div>""", unsafe_allow_html=True)

    # Category quick-filters
    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    categories = {
        "💧 Hydrators":   ["hyaluronic acid", "glycerin", "sodium hyaluronate", "squalane", "aloe vera"],
        "🔬 Actives":     ["niacinamide", "retinol", "salicylic acid", "glycolic acid", "lactic acid", "azelaic acid"],
        "🛡️ Barrier":    ["ceramide", "peptide", "allantoin", "centella asiatica", "panthenol"],
        "☀️ Sun + Antioxidants": ["zinc oxide", "titanium dioxide", "vitamin c", "tocopherol", "ferulic acid"],
        "⚠️ Watch Out":  ["benzoyl peroxide", "witch hazel", "phenoxyethanol"],
    }

    cat_cols = st.columns(len(categories))
    selected_cat = st.session_state.get("ing_category", None)
    for i, (cat_label, _) in enumerate(categories.items()):
        with cat_cols[i]:
            active = selected_cat == cat_label
            if st.button(cat_label, key=f"cat_{i}", use_container_width=True):
                if active:
                    st.session_state.ing_category = None
                else:
                    st.session_state.ing_category = cat_label
                st.rerun()

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

    # Determine which ingredients to show
    show_all = not query and not selected_cat

    if query:
        q = query.lower().strip()
        q = ALIASES.get(q, q)
        # Match exact or partial
        matches = [k for k in INGREDIENT_DB if q in k or k in q]
        if not matches:
            # fuzzy: any word overlap
            matches = [k for k in INGREDIENT_DB if any(w in k for w in q.split())]
        ingredients_to_show = matches if matches else []
        if not ingredients_to_show:
            st.markdown(f"""
            <div style='background:white;border-radius:16px;padding:2rem;text-align:center;
                 box-shadow:0 2px 12px rgba(44,26,36,0.08)'>
              <div style='font-size:2rem;margin-bottom:0.5rem'>🔍</div>
              <div style='color:#A0788A;font-size:0.9rem'>
                No exact match for "<b>{query}</b>". Try a broader term, or browse categories above.
              </div>
            </div>""", unsafe_allow_html=True)
            return
    elif selected_cat:
        ingredients_to_show = categories.get(selected_cat, [])
    else:
        # Show all in A-Z order
        ingredients_to_show = sorted(INGREDIENT_DB.keys())

    if show_all:
        st.markdown(f"""
        <div style='color:#A0788A;font-size:0.85rem;margin-bottom:1rem'>
          Showing all <b>{len(ingredients_to_show)}</b> ingredients in the database — search or select a category to filter
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style='color:#A0788A;font-size:0.85rem;margin-bottom:1rem'>
          <b>{len(ingredients_to_show)}</b> result{"s" if len(ingredients_to_show)!=1 else ""} found
        </div>""", unsafe_allow_html=True)

    # Render ingredient cards
    for i in range(0, len(ingredients_to_show), 3):
        cols = st.columns(3)
        for j in range(3):
            idx = i + j
            if idx < len(ingredients_to_show):
                key  = ingredients_to_show[idx]
                info = INGREDIENT_DB.get(key, DEFAULT_INFO)
                compat = analyze_compatibility(key, user_risk)
                badge_class = "safe-badge" if compat=="Safe" else "risky-badge" if compat=="Risky" else "neutral-badge"
                badge_icon  = "✅" if compat=="Safe" else "⚠️" if compat=="Risky" else "⚪"
                safe_for_str  = ", ".join(info.get("safe_for", [])) or "All types"
                risky_for_str = ", ".join(info.get("risky_for", [])) or "None"

                with cols[j]:
                    with st.expander(f"{info['icon']}  {key.title()}", expanded=(len(ingredients_to_show)==1)):
                        st.markdown(f"""
                        <div style='padding:0.3rem 0'>
                          <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:0.8rem'>
                            <div style='font-family:Cormorant Garamond,serif;font-size:1.3rem;color:#2C1A24'>{key.title()}</div>
                            <span class='{badge_class}'>{badge_icon} {compat}</span>
                          </div>
                          <div style='font-size:0.85rem;color:#6B4A58;line-height:1.6;margin-bottom:0.8rem'>
                            {info["description"]}
                          </div>
                          <div style='background:#FAE8ED;border-radius:10px;padding:0.7rem;margin-bottom:0.5rem'>
                            <div style='font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A;margin-bottom:0.3rem'>Benefits</div>
                            <div style='font-size:0.82rem;color:#2C1A24'>{info["benefits"]}</div>
                          </div>
                          <div style='display:flex;gap:0.5rem;flex-wrap:wrap'>
                            <div style='background:#D4EAD0;border-radius:8px;padding:0.4rem 0.7rem;flex:1;min-width:100px'>
                              <div style='font-size:0.65rem;text-transform:uppercase;color:#A0788A;margin-bottom:0.2rem'>Safe for</div>
                              <div style='font-size:0.78rem;color:#2D5A28'>{safe_for_str}</div>
                            </div>
                            <div style='background:#FAD5D5;border-radius:8px;padding:0.4rem 0.7rem;flex:1;min-width:100px'>
                              <div style='font-size:0.65rem;text-transform:uppercase;color:#A0788A;margin-bottom:0.2rem'>Caution for</div>
                              <div style='font-size:0.78rem;color:#8B2020'>{risky_for_str}</div>
                            </div>
                          </div>
                        </div>""", unsafe_allow_html=True)
