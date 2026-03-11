import streamlit as st
import json
import hashlib
import os
from pathlib import Path
from datetime import datetime

USERS_FILE = "data/users.json"

def load_users():
    Path("data").mkdir(exist_ok=True)
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE) as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def _ensure_demo_user():
    users = load_users()
    if "demo" not in users:
        users["demo"] = {
            "password": hash_password("demo123"),
            "name": "Demo User",
            "created_at": datetime.now().isoformat()
        }
        save_users(users)

def _auth_styles():
    """Inject dark auth page styles."""
    st.markdown("""
    <style>
    .stApp { background: linear-gradient(135deg, #1a0a10 0%, #2C1A24 40%, #1a0f1a 100%) !important; }
    .main .block-container { padding: 0 !important; max-width: 100% !important; }
    #MainMenu, footer, header { visibility: hidden; }

    /* Input fields */
    div[data-testid="stTextInput"] input {
        background: rgba(255,255,255,0.06) !important;
        border: 1.5px solid rgba(232,132,154,0.3) !important;
        border-radius: 12px !important;
        color: #fff !important;
        font-size: 0.95rem !important;
        padding: 0.75rem 1rem !important;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #E8849A !important;
        box-shadow: 0 0 0 3px rgba(232,132,154,0.15) !important;
    }
    div[data-testid="stTextInput"] label {
        color: rgba(255,255,255,0.6) !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        letter-spacing: 0.5px !important;
    }

    /* Primary button */
    .auth-primary div[data-testid="stButton"] > button {
        background: linear-gradient(135deg, #E8849A, #C4617A) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        padding: 0.75rem !important;
        box-shadow: 0 4px 20px rgba(196,97,122,0.4) !important;
    }

    /* Secondary / ghost button */
    .auth-secondary div[data-testid="stButton"] > button {
        background: transparent !important;
        color: rgba(255,255,255,0.55) !important;
        border: 1.5px solid rgba(255,255,255,0.15) !important;
        border-radius: 12px !important;
        font-size: 0.88rem !important;
        box-shadow: none !important;
    }
    .auth-secondary div[data-testid="stButton"] > button:hover {
        border-color: rgba(232,132,154,0.5) !important;
        color: #E8849A !important;
    }
    </style>
    """, unsafe_allow_html=True)


def login_page():
    _ensure_demo_user()
    _auth_styles()

    # ── Centre column layout ──────────────────────────────────────────────
    _, centre, _ = st.columns([1, 1.4, 1])

    with centre:
        # Logo
        st.markdown("""
        <div style='text-align:center;padding:3rem 0 2rem'>
          <div style='display:inline-flex;align-items:center;justify-content:center;
               width:64px;height:64px;background:linear-gradient(135deg,#E8849A,#C4617A);
               border-radius:20px;font-size:1.8rem;margin-bottom:1rem;
               box-shadow:0 8px 32px rgba(196,97,122,0.45)'>&#10024;</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:2.4rem;font-weight:300;
               color:#fff;letter-spacing:-0.5px;line-height:1'>SkinScript</div>
          <div style='color:rgba(255,255,255,0.4);font-size:0.85rem;margin-top:0.3rem;
               font-weight:300;letter-spacing:1px'>SKIN INTELLIGENCE</div>
        </div>
        """, unsafe_allow_html=True)

        # Card container (top)
        st.markdown("""
        <div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(20px);
             border:1px solid rgba(255,255,255,0.10);border-radius:24px;
             padding:2.5rem 2.2rem 1.5rem;box-shadow:0 24px 64px rgba(0,0,0,0.4)'>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.7rem;font-weight:300;
               color:#fff;margin-bottom:0.3rem'>Welcome back</div>
          <div style='color:rgba(255,255,255,0.4);font-size:0.85rem;margin-bottom:2rem'>
            Sign in to your account to continue</div>
        </div>
        """, unsafe_allow_html=True)

        # Inputs sit outside the card so Streamlit can render them properly
        username = st.text_input("USERNAME", placeholder="Enter your username", key="login_user")
        password = st.text_input("PASSWORD", type="password", placeholder="Enter your password", key="login_pass")

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        st.markdown("<div class='auth-primary'>", unsafe_allow_html=True)
        if st.button("Sign In  →", use_container_width=True, key="do_login"):
            users = load_users()
            if username in users and users[username]["password"] == hash_password(password):
                st.session_state.logged_in = True
                st.session_state.user = username
                st.session_state.page = "dashboard"
                st.rerun()
            else:
                st.error("Incorrect username or password. Please try again.")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div style='display:flex;align-items:center;gap:1rem;margin:1.2rem 0'>
          <div style='flex:1;height:1px;background:rgba(255,255,255,0.1)'></div>
          <div style='color:rgba(255,255,255,0.25);font-size:0.75rem'>OR</div>
          <div style='flex:1;height:1px;background:rgba(255,255,255,0.1)'></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div class='auth-secondary'>", unsafe_allow_html=True)
        if st.button("Create a new account", use_container_width=True, key="go_signup"):
            st.session_state.page = "signup"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)


def signup_page():
    _ensure_demo_user()
    _auth_styles()

    _, centre, _ = st.columns([1, 1.4, 1])

    with centre:
        # Logo
        st.markdown("""
        <div style='text-align:center;padding:2.5rem 0 1.5rem'>
          <div style='display:inline-flex;align-items:center;justify-content:center;
               width:56px;height:56px;background:linear-gradient(135deg,#E8849A,#C4617A);
               border-radius:18px;font-size:1.6rem;margin-bottom:0.8rem;
               box-shadow:0 8px 32px rgba(196,97,122,0.45)'>&#10024;</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:2.2rem;font-weight:300;
               color:#fff;letter-spacing:-0.5px'>SkinScript</div>
          <div style='color:rgba(255,255,255,0.35);font-size:0.8rem;margin-top:0.2rem;
               letter-spacing:1px'>SKIN INTELLIGENCE</div>
        </div>
        """, unsafe_allow_html=True)

        # Card header
        st.markdown("""
        <div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(20px);
             border:1px solid rgba(255,255,255,0.10);border-radius:24px;
             padding:2rem 2.2rem 1rem;box-shadow:0 24px 64px rgba(0,0,0,0.4)'>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.7rem;font-weight:300;
               color:#fff;margin-bottom:0.3rem'>Create account</div>
          <div style='color:rgba(255,255,255,0.4);font-size:0.85rem;margin-bottom:1.5rem'>
            Start your personalised skin journey</div>
        </div>
        """, unsafe_allow_html=True)

        # Fields
        name     = st.text_input("FULL NAME",       placeholder="Your name",             key="su_name")
        username = st.text_input("USERNAME",         placeholder="Choose a username",     key="su_user")
        password = st.text_input("PASSWORD",         type="password",
                                  placeholder="At least 6 characters",                   key="su_pass")
        confirm  = st.text_input("CONFIRM PASSWORD", type="password",
                                  placeholder="Repeat your password",                    key="su_conf")

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        st.markdown("<div class='auth-primary'>", unsafe_allow_html=True)
        if st.button("Create My Account  →", use_container_width=True, key="do_signup"):
            if not all([name, username, password, confirm]):
                st.error("Please fill in all fields.")
            elif password != confirm:
                st.error("Passwords do not match.")
            elif len(password) < 6:
                st.error("Password must be at least 6 characters.")
            else:
                users = load_users()
                if username in users:
                    st.error("Username already taken - please choose another.")
                else:
                    users[username] = {
                        "password": hash_password(password),
                        "name": name,
                        "created_at": datetime.now().isoformat()
                    }
                    save_users(users)
                    st.success("Account created! Signing you in...")
                    st.session_state.logged_in = True
                    st.session_state.user = username
                    st.session_state.page = "dashboard"
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div style='display:flex;align-items:center;gap:1rem;margin:1.2rem 0'>
          <div style='flex:1;height:1px;background:rgba(255,255,255,0.1)'></div>
          <div style='color:rgba(255,255,255,0.25);font-size:0.75rem'>OR</div>
          <div style='flex:1;height:1px;background:rgba(255,255,255,0.1)'></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div class='auth-secondary'>", unsafe_allow_html=True)
        if st.button("Back to Sign In", use_container_width=True, key="back_login"):
            st.session_state.page = "login"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)
