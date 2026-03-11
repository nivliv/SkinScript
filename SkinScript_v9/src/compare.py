import streamlit as st
from src.utils.data_manager import load_user_history
from datetime import datetime

def compare_page(user):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Before & After
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Compare Scans
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          Side-by-side comparison of any two skin scans from your history
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    history = load_user_history(user)

    if len(history) < 2:
        st.markdown("""
        <div style='background:white;border-radius:20px;padding:3rem;text-align:center;
             box-shadow:0 2px 16px rgba(44,26,36,0.08);margin-top:2rem'>
          <div style='font-size:3rem;margin-bottom:1rem'>⚖️</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.8rem;font-weight:300;color:#A0788A'>
            Need at least 2 scans to compare
          </div>
          <div style='color:#C4B5C0;font-size:0.9rem;margin-top:0.5rem'>
            Complete more skin analyses to unlock the comparison board.
          </div>
        </div>
        """, unsafe_allow_html=True)
        return

    def format_date(scan):
        try:
            dt = datetime.fromisoformat(scan.get("date",""))
            return dt.strftime("%b %d, %Y %I:%M %p")
        except:
            return scan.get("date","Unknown")

    scan_labels = [f"Scan {i+1}: {format_date(s)} — SHI {s['shi']}" for i, s in enumerate(history)]

    col1, col2 = st.columns(2)
    with col1:
        idx_a = st.selectbox("Select First Scan", range(len(history)),
                              format_func=lambda i: scan_labels[i], index=0, key="scan_a")
    with col2:
        idx_b = st.selectbox("Select Second Scan", range(len(history)),
                              format_func=lambda i: scan_labels[i], index=len(history)-1, key="scan_b")

    scan_a = history[idx_a]
    scan_b = history[idx_b]

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # Main comparison
    col_a, col_mid, col_b = st.columns([5, 1, 5])

    def shi_color(shi):
        return "#2D5A28" if shi>=70 else "#7A5C20" if shi>=40 else "#8B2020"
    def risk_style(risk):
        if risk == "Low Risk":
            return "#D4EAD0", "#2D5A28"
        elif risk == "Medium Risk":
            return "#FBF0D9", "#7A5C20"
        return "#FAD5D5", "#8B2020"

    with col_a:
        shi_a = scan_a.get("shi", 0)
        risk_a = scan_a.get("risk", "")
        rbg_a, rco_a = risk_style(risk_a)
        st.markdown(f"""
        <div class='compare-box'>
          <div class='scan-date'>📅 {format_date(scan_a)}</div>
          <div class='scan-shi' style='color:{shi_color(shi_a)}'>{shi_a}</div>
          <div style='font-size:0.75rem;color:#A0788A;margin-bottom:1rem'>Skin Health Index</div>
          <span style='background:{rbg_a};color:{rco_a};padding:0.3rem 0.8rem;
               border-radius:999px;font-size:0.82rem;font-weight:600'>{risk_a}</span>
        </div>
        """, unsafe_allow_html=True)

        if "regions" in scan_a:
            st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
            for key, label in [("forehead","Forehead"),("left_cheek","Left Cheek"),
                                 ("right_cheek","Right Cheek"),("chin","Chin")]:
                r = scan_a["regions"].get(key, {})
                score = r.get("score", 0)
                st.markdown(f"""
                <div style='background:white;border-radius:12px;padding:0.8rem 1.2rem;
                     margin:0.4rem 0;box-shadow:0 2px 8px rgba(44,26,36,0.06);
                     display:flex;justify-content:space-between;align-items:center'>
                  <span style='font-size:0.85rem;color:#6B4A58'>{label}</span>
                  <span style='font-family:Cormorant Garamond,serif;font-size:1.5rem;
                       color:{shi_color(score)}'>{score}</span>
                </div>""", unsafe_allow_html=True)

    with col_mid:
        st.markdown("""
        <div style='display:flex;align-items:center;justify-content:center;height:100%;
             padding-top:6rem;font-size:1.5rem;color:#E8849A'>VS</div>
        """, unsafe_allow_html=True)

    with col_b:
        shi_b = scan_b.get("shi", 0)
        risk_b = scan_b.get("risk", "")
        rbg_b, rco_b = risk_style(risk_b)
        st.markdown(f"""
        <div class='compare-box'>
          <div class='scan-date'>📅 {format_date(scan_b)}</div>
          <div class='scan-shi' style='color:{shi_color(shi_b)}'>{shi_b}</div>
          <div style='font-size:0.75rem;color:#A0788A;margin-bottom:1rem'>Skin Health Index</div>
          <span style='background:{rbg_b};color:{rco_b};padding:0.3rem 0.8rem;
               border-radius:999px;font-size:0.82rem;font-weight:600'>{risk_b}</span>
        </div>
        """, unsafe_allow_html=True)

        if "regions" in scan_b:
            st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
            for key, label in [("forehead","Forehead"),("left_cheek","Left Cheek"),
                                 ("right_cheek","Right Cheek"),("chin","Chin")]:
                r = scan_b["regions"].get(key, {})
                score = r.get("score", 0)
                st.markdown(f"""
                <div style='background:white;border-radius:12px;padding:0.8rem 1.2rem;
                     margin:0.4rem 0;box-shadow:0 2px 8px rgba(44,26,36,0.06);
                     display:flex;justify-content:space-between;align-items:center'>
                  <span style='font-size:0.85rem;color:#6B4A58'>{label}</span>
                  <span style='font-family:Cormorant Garamond,serif;font-size:1.5rem;
                       color:{shi_color(score)}'>{score}</span>
                </div>""", unsafe_allow_html=True)

    # Delta summary
    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)
    delta = shi_b - shi_a
    delta_icon = "📈" if delta > 0 else "📉" if delta < 0 else "➡️"
    delta_color = "#2D5A28" if delta > 0 else "#8B2020" if delta < 0 else "#7A5C20"
    delta_text = "improvement" if delta > 0 else "decline" if delta < 0 else "no change"

    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#FAE8ED,#EDE8FA);border-radius:20px;
         padding:2rem;text-align:center;box-shadow:0 2px 16px rgba(44,26,36,0.08)'>
      <div style='font-size:2rem;margin-bottom:0.5rem'>{delta_icon}</div>
      <div style='font-family:Cormorant Garamond,serif;font-size:3rem;font-weight:300;color:{delta_color}'>
        {delta:+d}
      </div>
      <div style='color:#6B4A58;font-size:0.9rem'>
        SHI points — a <b>{abs(delta)} point {delta_text}</b> between these two scans
      </div>
    </div>
    """, unsafe_allow_html=True)
