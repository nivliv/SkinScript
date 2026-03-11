import streamlit as st
import plotly.graph_objects as go
from datetime import datetime

ROSE = "#E8849A"
BLUSH = "#F2B5C0"
SAGE = "#A8C5A0"
LAVENDER = "#C4B5E8"
CREAM = "#FDF8F5"

def render_trend_chart(history: list):
    if not history:
        return

    dates = []
    scores = []
    for scan in history:
        try:
            dt = datetime.fromisoformat(scan["date"])
            dates.append(dt.strftime("%b %d"))
        except:
            dates.append("?")
        scores.append(scan.get("shi", 0))

    fig = go.Figure()

    # Gradient fill area
    fig.add_trace(go.Scatter(
        x=dates, y=scores,
        mode="lines+markers",
        name="SHI",
        line=dict(color=ROSE, width=3, shape="spline"),
        marker=dict(size=8, color=ROSE, line=dict(color="white", width=2)),
        fill="tozeroy",
        fillcolor="rgba(232,132,154,0.10)",
        hovertemplate="<b>%{x}</b><br>SHI: %{y}<extra></extra>"
    ))

    # Risk zone lines
    fig.add_hline(y=70, line_dash="dot", line_color=SAGE, opacity=0.6,
                  annotation_text="Low Risk Threshold", annotation_font_size=10,
                  annotation_font_color=SAGE)
    fig.add_hline(y=40, line_dash="dot", line_color="#F0C98A", opacity=0.6,
                  annotation_text="Medium Risk Threshold", annotation_font_size=10,
                  annotation_font_color="#C4956A")

    fig.update_layout(
        height=280,
        paper_bgcolor="white",
        plot_bgcolor="white",
        margin=dict(l=10, r=10, t=20, b=30),
        yaxis=dict(range=[0, 105], showgrid=True, gridcolor="#FAE8ED",
                   tickfont=dict(size=11, color="#A0788A")),
        xaxis=dict(showgrid=False, tickfont=dict(size=10, color="#A0788A")),
        font=dict(family="DM Sans"),
        showlegend=False,
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_healing_velocity_chart(history: list):
    if len(history) < 2:
        st.markdown("""
        <div style='background:white;border-radius:16px;padding:2rem;text-align:center;
             box-shadow:0 2px 12px rgba(44,26,36,0.07)'>
          <div style='color:#C4B5C0;font-size:0.9rem'>Need 2+ scans for velocity tracking</div>
        </div>
        """, unsafe_allow_html=True)
        return

    velocities = []
    labels = []
    for i in range(1, len(history)):
        v = history[i]["shi"] - history[i-1]["shi"]
        velocities.append(v)
        try:
            dt = datetime.fromisoformat(history[i]["date"])
            labels.append(dt.strftime("%b %d"))
        except:
            labels.append(f"Scan {i+1}")

    colors = [SAGE if v >= 0 else ROSE for v in velocities]

    fig = go.Figure(go.Bar(
        x=labels,
        y=velocities,
        marker_color=colors,
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Change: %{y:+d}<extra></extra>"
    ))

    fig.update_layout(
        height=280,
        paper_bgcolor="white",
        plot_bgcolor="white",
        margin=dict(l=10, r=10, t=20, b=30),
        yaxis=dict(showgrid=True, gridcolor="#FAE8ED",
                   tickfont=dict(size=11, color="#A0788A"), zeroline=True,
                   zerolinecolor="#E8849A", zerolinewidth=1.5),
        xaxis=dict(showgrid=False, tickfont=dict(size=10, color="#A0788A")),
        font=dict(family="DM Sans"),
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_region_radar(regions: dict):
    """Render a radar chart for regional skin scores"""
    labels = ["Forehead", "Left Cheek", "Right Cheek", "Chin"]
    keys = ["forehead", "left_cheek", "right_cheek", "chin"]
    values = [regions.get(k, {}).get("score", 0) for k in keys]
    values.append(values[0])  # close the polygon
    labels.append(labels[0])

    fig = go.Figure(go.Scatterpolar(
        r=values,
        theta=labels,
        fill='toself',
        fillcolor="rgba(232,132,154,0.15)",
        line=dict(color=ROSE, width=2),
        marker=dict(size=6, color=ROSE)
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(size=9)),
            angularaxis=dict(tickfont=dict(size=11, color="#6B4A58"))
        ),
        paper_bgcolor="white",
        height=280,
        margin=dict(l=20, r=20, t=20, b=20),
        showlegend=False,
        font=dict(family="DM Sans")
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
