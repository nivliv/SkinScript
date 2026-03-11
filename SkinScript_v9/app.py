import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

st.set_page_config(
    page_title="SkinScript – Skin Intelligence",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Always hide the default Streamlit sidebar page-list nav ───────────────
st.markdown("""
<style>
/* Hide Streamlit's auto-generated multipage nav */
[data-testid="stSidebarNav"] { display: none !important; }
[data-testid="stSidebarNavItems"] { display: none !important; }
div[data-testid="stSidebarNav"] { display: none !important; }
/* Remove the default collapse arrow on public pages */
</style>
""", unsafe_allow_html=True)

# Load CSS
try:
    with open("assets/style.css") as f:
        st.markdown("<style>{}</style>".format(f.read()), unsafe_allow_html=True)
except Exception:
    pass

# Seed demo data
try:
    from src.utils.data_manager import seed_demo_data
    seed_demo_data("demo")
except Exception:
    pass

# Session defaults
for key, val in [("logged_in", False), ("user", None), ("page", "landing")]:
    if key not in st.session_state:
        st.session_state[key] = val

# ── Router ────────────────────────────────────────────────────────────────
page = st.session_state.page

if not st.session_state.logged_in:
    # No sidebar at all on public pages
    st.markdown("""
    <style>
    section[data-testid="stSidebar"] { display: none !important; }
    button[data-testid="collapsedControl"] { display: none !important; }
    </style>""", unsafe_allow_html=True)

    if page == "landing":
        from src.landing import landing_page
        landing_page()

        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        st.markdown("""
        <style>
        .cta-col div[data-testid="stButton"] button {
            white-space: nowrap !important;
            font-size: 1rem !important;
            font-weight: 600 !important;
            padding: 0.65rem 2rem !important;
            border-radius: 999px !important;
            min-height: 48px !important;
        }
        </style>""", unsafe_allow_html=True)
        _, cl, cg, cr, _ = st.columns([2.2, 1.4, 0.2, 1.4, 2.2])
        with cl:
            st.markdown("<div class='cta-col'>", unsafe_allow_html=True)
            if st.button("✨ Get Started", use_container_width=True, key="cta_signup"):
                st.session_state.page = "signup"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        with cr:
            st.markdown("<div class='cta-col'>", unsafe_allow_html=True)
            if st.button("Sign In →", use_container_width=True, key="cta_login"):
                st.session_state.page = "login"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    elif page == "login":
        from src.auth import login_page
        login_page()

    elif page == "signup":
        from src.auth import signup_page
        signup_page()

    else:
        st.session_state.page = "landing"
        st.rerun()

else:
    # Sidebar visible after login
    st.markdown("""
    <style>
    section[data-testid="stSidebar"] { display: flex !important; }
    </style>""", unsafe_allow_html=True)
    from src.main_app import main_app
    main_app()
