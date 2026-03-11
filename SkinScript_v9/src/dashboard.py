import streamlit as st
import json
from datetime import datetime, timedelta
from src.utils.data_manager import load_user_history
from src.components.charts import render_trend_chart, render_healing_velocity_chart
from src.components.notifications import render_notifications

def dashboard_page(user):
    history = load_user_history(user)

    # Header
    st.markdown(f"""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;
             color:#C4617A;font-weight:600;margin-bottom:0.3rem'>Good day ✨</div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;
             color:#2C1A24;margin:0'>{user.title()}'s Skin Dashboard</h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
            {datetime.now().strftime("%A, %B %d, %Y")} — Your daily skin intelligence report
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if not history:
        st.markdown("""
        <div style='background:white;border-radius:24px;padding:3rem;text-align:center;
             box-shadow:0 4px 24px rgba(196,97,122,0.1);margin:2rem 0'>
          <div style='font-size:4rem;margin-bottom:1rem'>🌸</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:2rem;font-weight:300;color:#2C1A24;margin-bottom:0.5rem'>
            Welcome to SkinScript!
          </div>
          <div style='color:#A0788A;font-size:0.95rem;max-width:400px;margin:0 auto'>
            Upload your first skin photo to get your Skin Health Index and personalized insights.
          </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🔬 Analyze My Skin Now", use_container_width=False):
            st.session_state.current_page = "analyze"
            st.rerun()
        return

    latest = history[-1]
    shi = latest.get("shi", 0)
    risk = latest.get("risk", "Unknown")
    prev_shi = history[-2].get("shi", shi) if len(history) > 1 else shi
    delta = shi - prev_shi
    total_scans = len(history)

    # Healing velocity
    if len(history) >= 3:
        recent = [h["shi"] for h in history[-5:]]
        velocity = (recent[-1] - recent[0]) / len(recent)
    else:
        velocity = 0

    # Plateau detection
    plateau = False
    if len(history) >= 4:
        last_4 = [h["shi"] for h in history[-4:]]
        if max(last_4) - min(last_4) < 3:
            plateau = True

    # Notifications
    render_notifications(shi, delta, velocity, plateau, risk)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    risk_color = "#2D5A28" if risk == "Low Risk" else "#7A5C20" if risk == "Medium Risk" else "#8B2020"
    risk_bg = "#D4EAD0" if risk == "Low Risk" else "#FBF0D9" if risk == "Medium Risk" else "#FAD5D5"
    vel_icon = "📈" if velocity > 0 else "📉" if velocity < 0 else "➡️"
    delta_sign = "+" if delta > 0 else ""

    # CNN acne level from latest scan
    cnn_info = latest.get("cnn_acne", {})
    cnn_level = cnn_info.get("level", "—")
    cnn_icon_map = {"Clear": "✅", "Mild": "🟡", "Moderate": "🟠", "Severe": "🔴", "—": "—"}
    cnn_icon = cnn_icon_map.get(cnn_level, "—")

    with col1:
        st.markdown(f"""
        <div class='metric-card'>
          <div class='label'>Skin Health Index</div>
          <div class='value' style='color:{"#2D5A28" if shi>=70 else "#7A5C20" if shi>=40 else "#8B2020"}'>{shi}</div>
          <div class='sub'>out of 100</div>
        </div>""", unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class='metric-card'>
          <div class='label'>Risk Level</div>
          <div style='margin-top:0.8rem'>
            <span class='risk-badge' style='background:{risk_bg};color:{risk_color};font-size:0.95rem;padding:0.5rem 1.2rem'>
              {risk}
            </span>
          </div>
          <div class='sub' style='margin-top:0.8rem'>Current assessment</div>
        </div>""", unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='metric-card'>
          <div class='label'>Weekly Change</div>
          <div class='value' style='color:{"#2D5A28" if delta>=0 else "#8B2020"}'>{delta_sign}{delta}</div>
          <div class='sub'>vs. last scan</div>
        </div>""", unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class='metric-card'>
          <div class='label'>Acne Level (CNN)</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:2rem;color:#2C1A24;margin:0.5rem 0'>{cnn_icon} {cnn_level}</div>
          <div class='sub'>{vel_icon} Healing: {velocity:+.1f}/scan</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # Charts
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown("<div class='section-title'>Skin Trend</div>", unsafe_allow_html=True)
        render_trend_chart(history)

    with col_right:
        st.markdown("<div class='section-title'>Healing Velocity</div>", unsafe_allow_html=True)
        render_healing_velocity_chart(history)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # Region scores from latest scan
    if "regions" in latest:
        st.markdown("<div class='section-title'>Latest Region Analysis</div>", unsafe_allow_html=True)
        regions = latest["regions"]
        cols = st.columns(4)
        region_names = ["Forehead", "Left Cheek", "Right Cheek", "Chin"]
        region_keys = ["forehead", "left_cheek", "right_cheek", "chin"]
        for i, (name, key) in enumerate(zip(region_names, region_keys)):
            with cols[i]:
                data = regions.get(key, {})
                score = data.get("score", 0)
                color = "#2D5A28" if score >= 70 else "#7A5C20" if score >= 40 else "#8B2020"
                st.markdown(f"""
                <div class='region-card'>
                  <div class='region-name'>{name}</div>
                  <div class='region-score' style='color:{color}'>{score}</div>
                  <div style='font-size:0.75rem;color:#A0788A;margin-top:0.4rem'>
                    Redness: {data.get("redness",0):.0f}% |
                    Texture: {data.get("texture",0):.0f}
                  </div>
                </div>""", unsafe_allow_html=True)

    # Today's insights
    st.markdown("<div class='section-title'>Today's Insights</div>", unsafe_allow_html=True)
    insights = generate_insights(latest)
    cols = st.columns(3)
    for i, insight in enumerate(insights):
        with cols[i % 3]:
            st.markdown(f"""
            <div style='background:white;border-radius:16px;padding:1.4rem;
                 box-shadow:0 2px 16px rgba(44,26,36,0.08);height:100%'>
              <div style='font-size:1.5rem;margin-bottom:0.5rem'>{insight["icon"]}</div>
              <div style='font-weight:600;color:#2C1A24;font-size:0.9rem;margin-bottom:0.3rem'>
                {insight["title"]}
              </div>
              <div style='color:#6B4A58;font-size:0.82rem;line-height:1.6'>
                {insight["text"]}
              </div>
            </div>""", unsafe_allow_html=True)


def generate_insights(scan):
    shi = scan.get("shi", 50)
    regions = scan.get("regions", {})
    insights = []

    avg_redness = 0
    count = 0
    for r in regions.values():
        avg_redness += r.get("redness", 0)
        count += 1
    avg_redness = avg_redness / count if count > 0 else 0

    if avg_redness > 60:
        insights.append({"icon": "🌡️", "title": "Redness Detected",
            "text": "Your skin shows elevated redness. Consider a calming routine with Centella Asiatica or Niacinamide."})
    elif avg_redness > 30:
        insights.append({"icon": "🌸", "title": "Mild Redness",
            "text": "Slight redness noticed. A gentle moisturizer can help soothe your skin barrier."})
    else:
        insights.append({"icon": "✅", "title": "Low Redness",
            "text": "Great! Your skin shows minimal redness. Keep up your current routine."})

    if shi >= 70:
        insights.append({"icon": "🌟", "title": "Skin Thriving",
            "text": "Your SHI score is excellent! Maintain consistency in your skincare routine."})
    elif shi >= 40:
        insights.append({"icon": "💧", "title": "Skin Needs Hydration",
            "text": "Consider adding Hyaluronic Acid or a barrier-repair serum to your evening routine."})
    else:
        insights.append({"icon": "⚠️", "title": "Skin Needs Attention",
            "text": "Your skin is struggling. Simplify your routine and focus on gentle, barrier-repairing products."})

    insights.append({"icon": "🔄", "title": "Consistency Tip",
        "text": "Track your skin weekly for best results. Consistent monitoring helps detect patterns early."})

    return insights
