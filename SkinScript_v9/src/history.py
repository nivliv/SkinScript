import streamlit as st
from src.utils.data_manager import load_user_history
from src.components.charts import render_trend_chart
from datetime import datetime


def _pdf_download_button(user, history):
    if not history:
        return
    try:
        from src.utils.pdf_exporter import generate_pdf_report
        latest    = history[-1]
        pdf_bytes = generate_pdf_report(user, latest, history)
        fname     = "SkinScript_{}_{}.pdf".format(user, datetime.now().strftime("%Y%m%d"))
        st.download_button(
            label="📄 Export PDF Report",
            data=pdf_bytes,
            file_name=fname,
            mime="application/pdf",
            use_container_width=True,
        )
    except ImportError:
        st.warning("fpdf2 not installed. Run: pip install fpdf2")
    except Exception as e:
        st.error("PDF generation failed: {}".format(e))


def history_page(user):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Your Journey
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Skin History
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          Track your skin's transformation over time
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    history = load_user_history(user)

    if not history:
        st.markdown("""
        <div style='background:white;border-radius:20px;padding:3rem;text-align:center;
             box-shadow:0 2px 16px rgba(44,26,36,0.08);margin-top:2rem'>
          <div style='font-size:3rem;margin-bottom:1rem'>📋</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.8rem;font-weight:300;color:#A0788A;margin-bottom:0.5rem'>
            No History Yet
          </div>
          <div style='color:#C4B5C0;font-size:0.9rem'>
            Complete your first skin analysis to start tracking your journey.
          </div>
        </div>
        """, unsafe_allow_html=True)
        return

    shi_scores = [h["shi"] for h in history]
    best_shi   = max(shi_scores)
    avg_shi    = sum(shi_scores) / len(shi_scores)
    improvement = shi_scores[-1] - shi_scores[0]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown("""<div class='metric-card'>
          <div class='label'>Total Scans</div>
          <div class='value'>{}</div>
          <div class='sub'>All time</div>
        </div>""".format(len(history)), unsafe_allow_html=True)
    with c2:
        st.markdown("""<div class='metric-card'>
          <div class='label'>Best SHI</div>
          <div class='value' style='color:#2D5A28'>{}</div>
          <div class='sub'>Personal best</div>
        </div>""".format(best_shi), unsafe_allow_html=True)
    with c3:
        st.markdown("""<div class='metric-card'>
          <div class='label'>Average SHI</div>
          <div class='value'>{:.0f}</div>
          <div class='sub'>Overall average</div>
        </div>""".format(avg_shi), unsafe_allow_html=True)
    with c4:
        imp_color = "#2D5A28" if improvement >= 0 else "#8B2020"
        st.markdown("""<div class='metric-card'>
          <div class='label'>Overall Progress</div>
          <div class='value' style='color:{}'>{:+.0f}</div>
          <div class='sub'>Since first scan</div>
        </div>""".format(imp_color, improvement), unsafe_allow_html=True)

    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
    _pdf_download_button(user, history)

    st.markdown("<div class='section-title'>SHI Timeline</div>", unsafe_allow_html=True)
    render_trend_chart(history)

    st.markdown("<div class='section-title'>Scan Records</div>", unsafe_allow_html=True)

    for scan in reversed(history):
        date_str = scan.get("date", "")
        try:
            dt           = datetime.fromisoformat(date_str)
            display_date = dt.strftime("%B %d, %Y at %I:%M %p")
        except Exception:
            display_date = date_str

        shi  = scan.get("shi", 0)
        risk = scan.get("risk", "Unknown")
        color = "#2D5A28" if risk == "Low Risk" else "#7A5C20" if risk == "Medium Risk" else "#8B2020"
        bg    = "#D4EAD0" if risk == "Low Risk" else "#FBF0D9" if risk == "Medium Risk" else "#FAD5D5"
        shi_color = "#2D5A28" if shi >= 70 else "#7A5C20" if shi >= 40 else "#8B2020"

        with st.expander("📅 {}  —  SHI: {}  |  {}".format(display_date, shi, risk)):
            col1, col2 = st.columns([1, 2])
            with col1:
                st.markdown("""
                <div style='background:white;border-radius:16px;padding:1.5rem;text-align:center;
                     box-shadow:0 2px 12px rgba(44,26,36,0.08)'>
                  <div style='font-family:Cormorant Garamond,serif;font-size:4rem;font-weight:300;color:{}'>{}</div>
                  <div style='font-size:0.78rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>Skin Health Index</div>
                  <div style='margin-top:0.8rem'>
                    <span style='background:{};color:{};padding:0.3rem 0.8rem;
                         border-radius:999px;font-size:0.8rem;font-weight:600'>{}</span>
                  </div>
                </div>""".format(shi_color, shi, bg, color, risk), unsafe_allow_html=True)

            with col2:
                if "regions" in scan:
                    regions = scan["regions"]
                    rcols   = st.columns(4)
                    for i, (key, label) in enumerate([
                        ("forehead","Forehead"), ("left_cheek","L.Cheek"),
                        ("right_cheek","R.Cheek"), ("chin","Chin")
                    ]):
                        r     = regions.get(key, {})
                        score = r.get("score", 0)
                        rc    = "#2D5A28" if score >= 70 else "#7A5C20" if score >= 40 else "#8B2020"
                        with rcols[i]:
                            st.markdown("""
                            <div class='region-card'>
                              <div class='region-name'>{}</div>
                              <div class='region-score' style='color:{}'>{}</div>
                            </div>""".format(label, rc, score), unsafe_allow_html=True)

                if "metrics" in scan:
                    m  = scan["metrics"]
                    mc = st.columns(4)
                    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
                    for i, (label, val) in enumerate([
                        ("Brightness", "{:.0f}".format(m.get("brightness", 0))),
                        ("Redness",    "{:.0f}%".format(m.get("redness", 0))),
                        ("Texture",    "{:.0f}".format(m.get("texture", 0))),
                        ("Acne",       "{:.0f}".format(m.get("acne", 0))),
                    ]):
                        with mc[i]:
                            st.markdown("""
                            <div style='background:#FAE8ED;border-radius:10px;padding:0.8rem;text-align:center'>
                              <div style='font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A;margin-bottom:0.3rem'>{}</div>
                              <div style='font-family:Cormorant Garamond,serif;font-size:1.5rem;color:#2C1A24'>{}</div>
                            </div>""".format(label, val), unsafe_allow_html=True)
