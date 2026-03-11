"""
Skin Calendar — monthly SHI heatmap view to spot patterns and correlations.
"""
import streamlit as st
from src.utils.data_manager import load_user_history
from datetime import datetime, date, timedelta
import calendar
import plotly.graph_objects as go

MONTH_NAMES = ["January","February","March","April","May","June",
               "July","August","September","October","November","December"]


def calendar_page(user: str):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Pattern Insights
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Skin Calendar
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          Monthly heatmap of your SHI scores — spot patterns, correlations, and progress
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    history = load_user_history(user)

    if not history:
        st.markdown("""
        <div style='background:white;border-radius:20px;padding:3rem;text-align:center;
             box-shadow:0 2px 16px rgba(44,26,36,0.08);margin-top:2rem'>
          <div style='font-size:3rem;margin-bottom:1rem'>📅</div>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.8rem;font-weight:300;color:#A0788A'>
            No scan data yet
          </div>
          <div style='color:#C4B5C0;font-size:0.9rem;margin-top:0.5rem'>
            Complete some skin analyses to populate your calendar.
          </div>
        </div>""", unsafe_allow_html=True)
        return

    # Build date → SHI map (keep highest SHI per day if multiple)
    date_shi = {}
    for scan in history:
        try:
            dt = datetime.fromisoformat(scan["date"])
            d  = dt.date().isoformat()
            if d not in date_shi or scan["shi"] > date_shi[d]:
                date_shi[d] = scan["shi"]
        except Exception:
            pass

    # Determine available months
    all_dates = sorted(date_shi.keys())
    if not all_dates:
        st.info("No valid dates found in scan history.")
        return

    first_dt = datetime.fromisoformat(all_dates[0])
    last_dt  = datetime.fromisoformat(all_dates[-1])

    # Month selector
    months_available = []
    y, m = first_dt.year, first_dt.month
    while (y, m) <= (last_dt.year, last_dt.month) or (y, m) == (date.today().year, date.today().month):
        months_available.append((y, m))
        m += 1
        if m > 12:
            m = 1; y += 1
        if len(months_available) > 36:
            break

    # Add current month if not there
    now = date.today()
    if (now.year, now.month) not in months_available:
        months_available.append((now.year, now.month))
    months_available = sorted(set(months_available))

    month_labels = [f"{MONTH_NAMES[m-1]} {y}" for y, m in months_available]
    default_idx  = len(months_available) - 1  # default to latest

    col_sel, col_stat = st.columns([2, 3])
    with col_sel:
        selected_label = st.selectbox("Select Month", month_labels, index=default_idx,
                                       label_visibility="collapsed")
        sel_idx = month_labels.index(selected_label)
        sel_year, sel_month = months_available[sel_idx]

    # Stats for selected month
    month_scores = {
        d: shi for d, shi in date_shi.items()
        if d.startswith(f"{sel_year}-{sel_month:02d}")
    }
    with col_stat:
        if month_scores:
            avg_m  = sum(month_scores.values()) / len(month_scores)
            best_m = max(month_scores.values())
            worst_m= min(month_scores.values())
            st.markdown(f"""
            <div style='background:white;border-radius:16px;padding:1rem 1.5rem;
                 box-shadow:0 2px 12px rgba(44,26,36,0.08);display:flex;gap:2rem;align-items:center'>
              <div style='text-align:center'>
                <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>Scans</div>
                <div style='font-family:Cormorant Garamond,serif;font-size:2rem;color:#2C1A24'>{len(month_scores)}</div>
              </div>
              <div style='text-align:center'>
                <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>Average SHI</div>
                <div style='font-family:Cormorant Garamond,serif;font-size:2rem;color:#2C1A24'>{avg_m:.0f}</div>
              </div>
              <div style='text-align:center'>
                <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>Best</div>
                <div style='font-family:Cormorant Garamond,serif;font-size:2rem;color:#2D5A28'>{best_m}</div>
              </div>
              <div style='text-align:center'>
                <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>Lowest</div>
                <div style='font-family:Cormorant Garamond,serif;font-size:2rem;color:#8B2020'>{worst_m}</div>
              </div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # ── Calendar grid ─────────────────────────────────────────────────────
    st.markdown(f"""
    <div style='font-family:Cormorant Garamond,serif;font-size:1.5rem;font-weight:300;
         color:#2C1A24;margin-bottom:1rem'>{MONTH_NAMES[sel_month-1]} {sel_year}</div>
    """, unsafe_allow_html=True)

    cal = calendar.monthcalendar(sel_year, sel_month)
    day_headers = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    # Header row
    hcols = st.columns(7)
    for i, h in enumerate(day_headers):
        with hcols[i]:
            st.markdown(f"""
            <div style='text-align:center;font-size:0.72rem;text-transform:uppercase;
                 letter-spacing:1px;color:#A0788A;padding:0.3rem 0;font-weight:600'>{h}</div>""",
            unsafe_allow_html=True)

    today_iso = date.today().isoformat()

    for week in cal:
        wcols = st.columns(7)
        for i, day_num in enumerate(week):
            with wcols[i]:
                if day_num == 0:
                    st.markdown("<div style='height:60px'></div>", unsafe_allow_html=True)
                else:
                    day_iso  = f"{sel_year}-{sel_month:02d}-{day_num:02d}"
                    shi_val  = date_shi.get(day_iso)
                    is_today = day_iso == today_iso

                    if shi_val is not None:
                        if shi_val >= 70:
                            bg, tc = "#D4EAD0", "#2D5A28"
                        elif shi_val >= 40:
                            bg, tc = "#FBF0D9", "#7A5C20"
                        else:
                            bg, tc = "#FAD5D5", "#8B2020"
                        inner = (
                            "<div style='font-size:0.7rem;color:" + tc + ";margin-bottom:1px'>"
                            + str(day_num) + "</div>"
                            "<div style='font-family:Cormorant Garamond,serif;font-size:1.1rem;"
                            "font-weight:400;color:" + tc + "'>"
                            + str(shi_val) + "</div>"
                        )
                    else:
                        bg = "white"
                        inner = (
                            "<div style='font-size:0.7rem;color:#C4B5C0'>" + str(day_num) + "</div>"
                            "<div style='font-size:0.75rem;color:#DDD0D5;margin-top:2px'>—</div>"
                        )

                    border = "2px solid #C4617A" if is_today else "1px solid rgba(242,181,192,0.25)"
                    st.markdown(
                        "<div style='background:" + bg + ";border:" + border + ";"
                        "border-radius:10px;padding:0.4rem;text-align:center;min-height:60px;"
                        "box-shadow:0 1px 4px rgba(44,26,36,0.06);margin:2px;cursor:default'>"
                        + inner + "</div>",
                        unsafe_allow_html=True
                    )

    # ── Legend ────────────────────────────────────────────────────────────
    st.markdown("""
    <div style='display:flex;gap:1.5rem;margin-top:1rem;flex-wrap:wrap'>
      <div style='display:flex;align-items:center;gap:0.5rem'>
        <div style='width:16px;height:16px;background:#D4EAD0;border-radius:4px'></div>
        <span style='font-size:0.78rem;color:#6B4A58'>Low Risk (SHI ≥ 70)</span>
      </div>
      <div style='display:flex;align-items:center;gap:0.5rem'>
        <div style='width:16px;height:16px;background:#FBF0D9;border-radius:4px'></div>
        <span style='font-size:0.78rem;color:#6B4A58'>Medium Risk (40–69)</span>
      </div>
      <div style='display:flex;align-items:center;gap:0.5rem'>
        <div style='width:16px;height:16px;background:#FAD5D5;border-radius:4px'></div>
        <span style='font-size:0.78rem;color:#6B4A58'>High Risk (SHI &lt; 40)</span>
      </div>
      <div style='display:flex;align-items:center;gap:0.5rem'>
        <div style='width:16px;height:16px;background:white;border:1px solid #FAE8ED;border-radius:4px'></div>
        <span style='font-size:0.78rem;color:#6B4A58'>No scan that day</span>
      </div>
    </div>""", unsafe_allow_html=True)

    # ── Full SHI timeline plotly chart ────────────────────────────────────
    if len(date_shi) > 1:
        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>All-Time SHI Timeline</div>", unsafe_allow_html=True)
        sorted_dates = sorted(date_shi.keys())
        x_vals = [d[5:] for d in sorted_dates]   # MM-DD
        y_vals = [date_shi[d] for d in sorted_dates]
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=sorted_dates, y=y_vals,
            mode="lines+markers",
            line=dict(color="#E8849A", width=2.5, shape="spline"),
            marker=dict(size=7, color="#E8849A", line=dict(color="white", width=2)),
            fill="tozeroy", fillcolor="rgba(232,132,154,0.08)",
            hovertemplate="<b>%{x}</b><br>SHI: %{y}<extra></extra>"
        ))
        fig.add_hline(y=70, line_dash="dot", line_color="#A8C5A0", opacity=0.7)
        fig.add_hline(y=40, line_dash="dot", line_color="#F0C98A", opacity=0.7)
        fig.update_layout(
            height=220, paper_bgcolor="white", plot_bgcolor="white",
            margin=dict(l=10, r=10, t=10, b=30),
            yaxis=dict(range=[0,105], showgrid=True, gridcolor="#FAE8ED",
                       tickfont=dict(size=10, color="#A0788A")),
            xaxis=dict(showgrid=False, tickfont=dict(size=9, color="#A0788A"),
                       tickangle=-30),
            font=dict(family="DM Sans"), showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
