import streamlit as st

def main_app():
    from src.dashboard         import dashboard_page
    from src.analyze           import analyze_page
    from src.scanner           import scanner_page
    from src.history           import history_page
    from src.compare           import compare_page
    from src.recommendations   import recommendations_page
    from src.quiz              import quiz_page
    from src.ai_advisor        import ai_advisor_page
    from src.routine_tracker   import routine_page
    from src.weather           import weather_page
    from src.ingredient_search import ingredient_search_page
    from src.gallery           import gallery_page
    from src.skin_calendar     import calendar_page
    from src.utils.data_manager      import load_user_history

    user = st.session_state.user

    # ── Clean sidebar ─────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("""
        <style>
        section[data-testid="stSidebar"] { background: #FFFFFF !important; }
        section[data-testid="stSidebar"] .block-container { padding: 1.2rem 0.8rem !important; }
        /* Nav button styles */
        .nav-section-label {
          font-size: 0.62rem; text-transform: uppercase; letter-spacing: 1.8px;
          color: #C4B5C0; font-weight: 700;
          padding: 0.8rem 0.4rem 0.3rem; margin-top: 0.4rem;
        }
        </style>

        <div style='text-align:center;padding:1.2rem 0 1rem;border-bottom:1px solid #FAE8ED;margin-bottom:0.8rem'>
          <div style='font-size:1.5rem;margin-bottom:0.2rem'>✨</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.6rem;font-weight:300;
               color:#2C1A24;letter-spacing:-0.5px'>SkinScript</div>
        </div>
        """, unsafe_allow_html=True)

        # User pill
        history_data = load_user_history(user)
        shi_now = history_data[-1].get("shi", 0) if history_data else None
        shi_color = "#2D5A28" if shi_now and shi_now >= 70 else "#7A5C20" if shi_now and shi_now >= 40 else "#8B2020"

        st.markdown("""
        <div style='background:linear-gradient(135deg,#FAE8ED,#EDE8FA);border-radius:14px;
             padding:0.8rem 1rem;margin-bottom:1rem;display:flex;align-items:center;gap:0.8rem'>
          <div style='font-size:1.3rem'>🌸</div>
          <div>
            <div style='font-weight:600;color:#2C1A24;font-size:0.9rem'>{}</div>
            <div style='font-size:0.72rem;color:#A0788A'>{}</div>
          </div>
        </div>
        """.format(
            user.title(),
            "SHI {}".format(shi_now) if shi_now else "No scans yet"
        ), unsafe_allow_html=True)

        if "current_page" not in st.session_state:
            st.session_state.current_page = "dashboard"
        cur = st.session_state.current_page

        def nav_btn(label, key):
            active = cur == key
            style_override = ""
            if active:
                style_override = """
                <style>
                div[data-testid="stButton"][key="nav_{}"] button {{
                  background: linear-gradient(135deg,#E8849A,#C4617A) !important;
                  color: white !important;
                }}
                </style>""".format(key)
                st.markdown(style_override, unsafe_allow_html=True)
            if st.button(label, key="nav_{}".format(key), use_container_width=True):
                st.session_state.current_page = key
                st.rerun()

        # ── Core ────────────────────────────────────────────────────────
        st.markdown("<div class='nav-section-label'>Core</div>", unsafe_allow_html=True)
        nav_btn("🏠  Dashboard",       "dashboard")
        nav_btn("🔬  Skin Analysis",   "analyze")
        nav_btn("💡  Recommendations", "recommendations")

        # ── Analysis Tools ──────────────────────────────────────────────
        st.markdown("<div class='nav-section-label'>Analysis Tools</div>", unsafe_allow_html=True)
        nav_btn("✨  Skin Advisor",       "ai_advisor")
        nav_btn("📦  Product Scanner",  "scanner")
        nav_btn("🌿  Ingredients",      "ingredient_search")
        nav_btn("🌤️  Weather Tips",    "weather")

        # ── My Journey ──────────────────────────────────────────────────
        st.markdown("<div class='nav-section-label'>My Journey</div>", unsafe_allow_html=True)
        nav_btn("✅  Routine Tracker",  "routine")
        nav_btn("📋  History",          "history")
        nav_btn("📸  Gallery",          "gallery")
        nav_btn("📅  Skin Calendar",    "calendar")
        nav_btn("⚖️  Compare Scans",   "compare")

        # ── Profile ─────────────────────────────────────────────────────
        st.markdown("<div class='nav-section-label'>Profile</div>", unsafe_allow_html=True)
        nav_btn("❓  Skin Type Quiz",   "quiz")

        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        if st.button("Sign Out", use_container_width=True, key="signout_btn"):
            st.session_state.logged_in    = False
            st.session_state.user         = None
            st.session_state.page         = "landing"
            st.session_state.current_page = "dashboard"
            st.rerun()

    # ── Route ────────────────────────────────────────────────────────────
    p = st.session_state.current_page
    if   p == "dashboard":         dashboard_page(user)
    elif p == "analyze":           analyze_page(user)
    elif p == "scanner":           scanner_page(user)
    elif p == "history":           history_page(user)
    elif p == "compare":           compare_page(user)
    elif p == "recommendations":   recommendations_page(user)
    elif p == "ai_advisor":        ai_advisor_page(user)
    elif p == "quiz":              quiz_page(user)
    elif p == "routine":           routine_page(user)
    elif p == "weather":           weather_page(user)
    elif p == "ingredient_search": ingredient_search_page(user)
    elif p == "gallery":           gallery_page(user)
    elif p == "calendar":          calendar_page(user)
    else:                          dashboard_page(user)
