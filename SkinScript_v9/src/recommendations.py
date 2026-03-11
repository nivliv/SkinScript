import streamlit as st
from src.utils.data_manager import load_user_history
from src.utils.recommendation_engine import get_recommendations

def recommendations_page(user):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Personalized for You
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Skincare Recommendations
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          AI-powered advice tailored to your skin condition and history
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    history = load_user_history(user)

    if not history:
        st.markdown("""
        <div style='background:white;border-radius:20px;padding:3rem;text-align:center;
             box-shadow:0 2px 16px rgba(44,26,36,0.08);margin-top:2rem'>
          <div style='font-size:3rem;margin-bottom:1rem'>💡</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.8rem;font-weight:300;color:#A0788A'>
            Analyze your skin first to get personalized recommendations
          </div>
        </div>
        """, unsafe_allow_html=True)
        return

    latest = history[-1]
    recs = get_recommendations(latest, history)

    # Hero recommendation
    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#F2B5C0,#C4617A);border-radius:24px;
         padding:2rem;color:white;margin-bottom:1.5rem'>
      <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;
           opacity:0.8;margin-bottom:0.5rem'>Top Recommendation</div>
      <div style='font-size:1.3rem;font-weight:400;line-height:1.5'>{recs["hero"]}</div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["🌿 Recommended", "🚫 Avoid", "🧴 Product Types"])

    with tab1:
        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        cols = st.columns(2)
        for i, item in enumerate(recs["recommended"]):
            with cols[i % 2]:
                st.markdown(f"""
                <div style='background:white;border-radius:16px;padding:1.4rem;
                     box-shadow:0 2px 12px rgba(44,26,36,0.08);margin-bottom:1rem;
                     border-left:4px solid #A8C5A0'>
                  <div style='display:flex;align-items:center;gap:0.8rem;margin-bottom:0.5rem'>
                    <div style='font-size:1.8rem'>{item["icon"]}</div>
                    <div style='font-weight:600;color:#2C1A24;font-size:0.95rem'>{item["name"]}</div>
                  </div>
                  <div style='font-size:0.83rem;color:#6B4A58;line-height:1.6'>{item["reason"]}</div>
                </div>""", unsafe_allow_html=True)

    with tab2:
        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        cols = st.columns(2)
        for i, item in enumerate(recs["avoid"]):
            with cols[i % 2]:
                st.markdown(f"""
                <div style='background:white;border-radius:16px;padding:1.4rem;
                     box-shadow:0 2px 12px rgba(44,26,36,0.08);margin-bottom:1rem;
                     border-left:4px solid #E8849A'>
                  <div style='display:flex;align-items:center;gap:0.8rem;margin-bottom:0.5rem'>
                    <div style='font-size:1.8rem'>{item["icon"]}</div>
                    <div style='font-weight:600;color:#2C1A24;font-size:0.95rem'>{item["name"]}</div>
                  </div>
                  <div style='font-size:0.83rem;color:#6B4A58;line-height:1.6'>{item["reason"]}</div>
                </div>""", unsafe_allow_html=True)

    with tab3:
        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        cols = st.columns(3)
        for i, item in enumerate(recs["product_types"]):
            with cols[i % 3]:
                st.markdown(f"""
                <div style='background:linear-gradient(135deg,#FAE8ED,#FDF8F5);
                     border-radius:16px;padding:1.5rem;text-align:center;
                     box-shadow:0 2px 12px rgba(44,26,36,0.08);margin-bottom:1rem'>
                  <div style='font-size:2.5rem;margin-bottom:0.8rem'>{item["icon"]}</div>
                  <div style='font-weight:600;color:#2C1A24;margin-bottom:0.4rem'>{item["name"]}</div>
                  <div style='font-size:0.8rem;color:#A0788A;line-height:1.5'>{item["tip"]}</div>
                </div>""", unsafe_allow_html=True)

    # Routine builder
    st.markdown("<div class='section-title'>Suggested Daily Routine</div>", unsafe_allow_html=True)
    routine = recs.get("routine", [])

    for step in routine:
        st.markdown(f"""
        <div style='background:white;border-radius:14px;padding:1rem 1.4rem;margin:0.5rem 0;
             box-shadow:0 2px 8px rgba(44,26,36,0.07);
             display:flex;align-items:center;gap:1rem'>
          <div style='background:linear-gradient(135deg,#FAE8ED,#F2B5C0);
               border-radius:10px;padding:0.6rem;font-size:1.3rem;min-width:44px;
               text-align:center'>{step["icon"]}</div>
          <div>
            <div style='font-weight:600;color:#2C1A24;font-size:0.88rem'>{step["step"]}</div>
            <div style='font-size:0.8rem;color:#A0788A'>{step["product"]}</div>
          </div>
          <div style='margin-left:auto;font-size:0.75rem;color:#C4617A;font-weight:600;
               background:#FAE8ED;padding:0.2rem 0.7rem;border-radius:999px'>{step["time"]}</div>
        </div>
        """, unsafe_allow_html=True)
