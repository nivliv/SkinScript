import streamlit as st

def landing_page():
    st.markdown("""
    <style>
    /* Hide streamlit chrome on landing */
    #MainMenu, footer, header { visibility: hidden; }
    .main .block-container { padding: 0 !important; max-width: 100% !important; }
    section[data-testid="stSidebar"] { display: none; }

    /* ── Animations ── */
    @keyframes fadeUp {
      from { opacity:0; transform:translateY(30px); }
      to   { opacity:1; transform:translateY(0); }
    }
    @keyframes fadeIn {
      from { opacity:0; } to { opacity:1; }
    }
    @keyframes float {
      0%,100% { transform: translateY(0px); }
      50%      { transform: translateY(-14px); }
    }
    @keyframes pulse {
      0%,100% { transform: scale(1); opacity:0.7; }
      50%      { transform: scale(1.08); opacity:1; }
    }
    @keyframes slideLeft {
      from { opacity:0; transform:translateX(40px); }
      to   { opacity:1; transform:translateX(0); }
    }
    @keyframes drift {
      0%   { transform: translate(0,0) rotate(0deg); }
      33%  { transform: translate(15px,-10px) rotate(120deg); }
      66%  { transform: translate(-10px,12px) rotate(240deg); }
      100% { transform: translate(0,0) rotate(360deg); }
    }
    @keyframes shimmer {
      0%   { background-position: -200% center; }
      100% { background-position:  200% center; }
    }
    @keyframes bounce {
      0%,100% { transform: translateY(0); }
      50%      { transform: translateY(-6px); }
    }

    .landing-hero {
      min-height: 100vh;
      background: linear-gradient(160deg, #FDF2F6 0%, #FAE8ED 25%, #EDE8FA 60%, #E8F4FD 100%);
      display: flex; flex-direction: column; align-items: center;
      justify-content: center; text-align: center;
      padding: 3rem 2rem; position: relative; overflow: hidden;
    }

    /* floating blobs */
    .blob {
      position: absolute; border-radius: 50%; pointer-events: none; opacity: 0.25;
    }
    .blob-1 { width:340px;height:340px;background:radial-gradient(#F2B5C0,transparent);
               top:-80px;left:-80px; animation: drift 14s ease-in-out infinite; }
    .blob-2 { width:280px;height:280px;background:radial-gradient(#C4B5E8,transparent);
               bottom:-60px;right:-60px; animation: drift 18s ease-in-out infinite reverse; }
    .blob-3 { width:200px;height:200px;background:radial-gradient(#A8C5A0,transparent);
               top:40%;right:8%; animation: drift 22s ease-in-out infinite; }
    .blob-4 { width:160px;height:160px;background:radial-gradient(#F0C98A,transparent);
               bottom:20%;left:6%; animation: drift 16s ease-in-out infinite reverse; }

    /* floating petals */
    .petal {
      position:absolute; font-size:1.5rem; pointer-events:none; opacity:0.5;
      animation: float 4s ease-in-out infinite;
    }

    .logo-wrap {
      animation: fadeUp 0.8s ease 0.1s both;
      margin-bottom: 0.5rem;
    }
    .logo-icon {
      font-size: 4.5rem;
      display: inline-block;
      animation: float 3s ease-in-out infinite;
      filter: drop-shadow(0 8px 24px rgba(196,97,122,0.3));
    }
    .logo-text {
      font-family: 'Cormorant Garamond', serif;
      font-size: 4rem; font-weight: 300; letter-spacing: -2px;
      background: linear-gradient(135deg, #C4617A 0%, #8A72C8 50%, #E8849A 100%);
      background-size: 200% auto;
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      animation: shimmer 4s linear infinite, fadeUp 0.8s ease 0.2s both;
    }
    .tagline {
      font-size: 1.1rem; font-weight: 300; color: #6B4A58;
      letter-spacing: 0.5px; margin-bottom: 0.5rem;
      animation: fadeUp 0.8s ease 0.4s both;
    }
    .sub-tagline {
      font-size: 0.9rem; color: #A0788A;
      animation: fadeUp 0.8s ease 0.55s both;
      margin-bottom: 2.5rem;
    }

    /* feature pills */
    .pill-row {
      display: flex; gap: 0.6rem; flex-wrap: wrap; justify-content: center;
      margin-bottom: 2.5rem;
      animation: fadeUp 0.8s ease 0.65s both;
    }
    .pill {
      background: white; border-radius: 999px;
      padding: 0.45rem 1.1rem; font-size: 0.82rem; font-weight: 500;
      color: #6B4A58; box-shadow: 0 2px 12px rgba(196,97,122,0.12);
      border: 1px solid rgba(242,181,192,0.4);
      display: flex; align-items: center; gap: 0.4rem;
    }

    /* CTA buttons */
    .cta-row {
      display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap;
      animation: fadeUp 0.8s ease 0.8s both;
      margin-bottom: 3rem;
    }
    .cta-primary {
      background: linear-gradient(135deg, #E8849A, #C4617A);
      color: white; border: none; border-radius: 999px;
      padding: 0.9rem 2.5rem; font-size: 1rem; font-weight: 600;
      cursor: pointer; box-shadow: 0 6px 24px rgba(196,97,122,0.35);
      transition: transform 0.2s, box-shadow 0.2s; letter-spacing: 0.3px;
      animation: bounce 2.5s ease 2s infinite;
    }
    .cta-primary:hover { transform: translateY(-2px); box-shadow: 0 10px 32px rgba(196,97,122,0.45); }
    .cta-secondary {
      background: white; color: #C4617A;
      border: 2px solid #E8849A; border-radius: 999px;
      padding: 0.9rem 2.5rem; font-size: 1rem; font-weight: 600;
      cursor: pointer; transition: all 0.2s;
    }
    .cta-secondary:hover { background: #FAE8ED; }

    /* feature cards strip */
    .features-strip {
      display: grid; grid-template-columns: repeat(3, 1fr);
      gap: 1rem; max-width: 860px; width: 100%;
      animation: fadeUp 0.8s ease 1s both;
    }
    .feat-card {
      background: white; border-radius: 20px; padding: 1.5rem;
      box-shadow: 0 4px 20px rgba(44,26,36,0.07);
      border: 1px solid rgba(242,181,192,0.2);
      transition: transform 0.2s;
    }
    .feat-card:hover { transform: translateY(-4px); }
    .feat-icon { font-size: 2rem; margin-bottom: 0.7rem; display: block; }
    .feat-title { font-weight: 700; font-size: 0.92rem; color: #2C1A24; margin-bottom: 0.3rem; }
    .feat-desc  { font-size: 0.8rem; color: #A0788A; line-height: 1.5; }

    /* scroll indicator */
    .scroll-hint {
      position: absolute; bottom: 1.5rem; left: 50%; transform: translateX(-50%);
      font-size: 0.75rem; color: #C4B5C0; letter-spacing: 1px;
      text-transform: uppercase; animation: fadeIn 1s ease 1.5s both;
    }
    .scroll-arrow { animation: bounce 1.5s ease infinite; display: block; font-size: 1rem; margin-top:0.2rem; }

    /* how it works */
    .steps-row {
      display: flex; gap: 0; max-width: 700px; width: 100%;
      animation: fadeUp 0.8s ease 1.1s both;
      margin-top: 2rem;
    }
    .step { flex:1; text-align:center; position:relative; padding: 0 1rem; }
    .step:not(:last-child)::after {
      content: '→'; position:absolute; right:-0.5rem; top:1.2rem;
      color:#E8849A; font-size:1.2rem;
    }
    .step-num {
      width:44px; height:44px; border-radius:50%;
      background:linear-gradient(135deg,#F2B5C0,#E8849A);
      color:white; font-weight:700; font-size:1rem;
      display:flex; align-items:center; justify-content:center;
      margin:0 auto 0.5rem;
    }
    .step-label { font-size:0.78rem; color:#6B4A58; font-weight:600; }
    </style>

    <div class='landing-hero'>
      <!-- background blobs -->
      <div class='blob blob-1'></div>
      <div class='blob blob-2'></div>
      <div class='blob blob-3'></div>
      <div class='blob blob-4'></div>

      <!-- floating petals -->
      <div class='petal' style='top:12%;left:10%;animation-delay:0s'>🌸</div>
      <div class='petal' style='top:20%;right:12%;animation-delay:1s;font-size:1rem'>✨</div>
      <div class='petal' style='bottom:25%;left:8%;animation-delay:2s;font-size:1.2rem'>🌿</div>
      <div class='petal' style='bottom:15%;right:10%;animation-delay:0.5s'>💧</div>
      <div class='petal' style='top:55%;left:3%;animation-delay:1.5s;font-size:0.9rem'>🌱</div>
      <div class='petal' style='top:35%;right:4%;animation-delay:3s;font-size:0.8rem'>⭐</div>

      <!-- logo -->
      <div class='logo-wrap'>
        <div class='logo-icon'>✨</div>
        <div class='logo-text'>SkinScript</div>
      </div>

      <div class='tagline'>Computer Vision Based Skin Health Tracking</div>
      <div class='sub-tagline'>& Ingredient Risk Analysis</div>

      <!-- feature pills -->
      <div class='pill-row'>
        <div class='pill'>🔬 AI Skin Analysis</div>
        <div class='pill'>📊 SHI Score Tracking</div>
        <div class='pill'>🌿 Ingredient Decoder</div>
        <div class='pill'>🌤️ Weather Skin Tips</div>
      </div>

      <!-- how it works -->
      <div class='steps-row'>
        <div class='step'>
          <div class='step-num'>1</div>
          <div style='font-size:1.5rem;margin-bottom:0.3rem'>📸</div>
          <div class='step-label'>Upload your photo</div>
        </div>
        <div class='step'>
          <div class='step-num'>2</div>
          <div style='font-size:1.5rem;margin-bottom:0.3rem'>🔬</div>
          <div class='step-label'>Get your SHI score</div>
        </div>
        <div class='step'>
          <div class='step-num'>3</div>
          <div style='font-size:1.5rem;margin-bottom:0.3rem'>💡</div>
          <div class='step-label'>Receive personalised advice</div>
        </div>
        <div class='step'>
          <div class='step-num'>4</div>
          <div style='font-size:1.5rem;margin-bottom:0.3rem'>📈</div>
          <div class='step-label'>Track your progress</div>
        </div>
      </div>

      <!-- feature cards -->
      <div style='height:2rem'></div>
      <div class='features-strip'>
        <div class='feat-card'>
          <span class='feat-icon'>🔬</span>
          <div class='feat-title'>Smart Skin Analysis</div>
          <div class='feat-desc'>Upload a face photo and get your Skin Health Index (0–100) with region-by-region breakdown</div>
        </div>
        <div class='feat-card'>
          <span class='feat-icon'>📦</span>
          <div class='feat-title'>Ingredient Decoder</div>
          <div class='feat-desc'>Paste any product's ingredient list to instantly check what's safe, risky, or neutral for your skin</div>
        </div>
        <div class='feat-card'>
          <span class='feat-icon'>📅</span>
          <div class='feat-title'>Skin Calendar</div>
          <div class='feat-desc'>Monthly heatmap of SHI scores to spot patterns, track triggers and celebrate progress</div>
        </div>
        <div class='feat-card'>
          <span class='feat-icon'>🌤️</span>
          <div class='feat-title'>Weather Skin Tips</div>
          <div class='feat-desc'>Real-time advice based on UV index, humidity and temperature in your location</div>
        </div>
        <div class='feat-card'>
          <span class='feat-icon'>✅</span>
          <div class='feat-title'>Routine Tracker</div>
          <div class='feat-desc'>Daily AM/PM checklist with streaks and 30-day consistency heatmap to build lasting habits</div>
        </div>
      </div>

      <div style='height:1rem'></div>
    </div>
    """, unsafe_allow_html=True)
