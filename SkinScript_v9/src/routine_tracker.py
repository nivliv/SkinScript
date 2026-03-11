"""
Routine Tracker — daily AM/PM skincare checklist with streak tracking.
Data stored in data/<user>_routine.json
"""
import streamlit as st
import json
from pathlib import Path
from datetime import datetime, date, timedelta

ROUTINE_DIR = Path("data")

DEFAULT_AM = [
    {"id": "am1", "step": "Cleanser",       "product": "Gentle pH-balanced face wash",    "icon": "🫧"},
    {"id": "am2", "step": "Toner/Essence",  "product": "Hydrating toner or essence",       "icon": "💧"},
    {"id": "am3", "step": "Serum",          "product": "Niacinamide or Vitamin C serum",   "icon": "⚗️"},
    {"id": "am4", "step": "Moisturiser",    "product": "Lightweight ceramide moisturiser", "icon": "🫗"},
    {"id": "am5", "step": "Sunscreen",      "product": "Mineral SPF 50",                  "icon": "☀️"},
]

DEFAULT_PM = [
    {"id": "pm1", "step": "Oil Cleanse",    "product": "Micellar water or cleansing balm",  "icon": "🌿"},
    {"id": "pm2", "step": "Cleanser",       "product": "Second cleanse with gentle wash",   "icon": "🫧"},
    {"id": "pm3", "step": "Treatment",      "product": "BHA / AHA / Retinol (as needed)",   "icon": "🔬"},
    {"id": "pm4", "step": "Serum",          "product": "Centella or Hyaluronic Acid serum", "icon": "💧"},
    {"id": "pm5", "step": "Moisturiser",    "product": "Rich ceramide + peptide cream",     "icon": "🛡️"},
    {"id": "pm6", "step": "Spot Treatment", "product": "Targeted treatment if needed",      "icon": "🎯"},
]


def _load_routine(user: str) -> dict:
    ROUTINE_DIR.mkdir(exist_ok=True)
    f = ROUTINE_DIR / f"{user}_routine.json"
    if f.exists():
        with open(f) as fp:
            return json.load(fp)
    return {"custom_am": DEFAULT_AM, "custom_pm": DEFAULT_PM, "log": {}}


def _save_routine(user: str, data: dict):
    with open(ROUTINE_DIR / f"{user}_routine.json", "w") as fp:
        json.dump(data, fp, indent=2)


def routine_page(user: str):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Daily Habits
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Routine Tracker
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          Track your AM & PM routine daily and build consistency streaks
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    data    = _load_routine(user)
    today   = date.today().isoformat()
    log     = data.get("log", {})
    am_steps = data.get("custom_am", DEFAULT_AM)
    pm_steps = data.get("custom_pm", DEFAULT_PM)

    # ── Stats row ────────────────────────────────────────────────────────
    streak     = _calc_streak(log)
    total_days = len([d for d, v in log.items() if v.get("am_done") or v.get("pm_done")])
    am_today   = log.get(today, {}).get("am_done", False)
    pm_today   = log.get(today, {}).get("pm_done", False)
    am_checked = set(log.get(today, {}).get("am_checked", []))
    pm_checked = set(log.get(today, {}).get("pm_checked", []))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class='metric-card'>
          <div class='label'>🔥 Current Streak</div>
          <div class='value' style='color:#C4617A'>{streak}</div>
          <div class='sub'>consecutive days</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class='metric-card'>
          <div class='label'>📅 Total Days Logged</div>
          <div class='value'>{total_days}</div>
          <div class='sub'>all time</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        am_icon = "✅" if am_today else "⬜"
        st.markdown(f"""<div class='metric-card'>
          <div class='label'>🌅 AM Routine Today</div>
          <div style='font-size:2rem;margin:0.3rem 0'>{am_icon}</div>
          <div class='sub'>{"Completed!" if am_today else "Not done yet"}</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        pm_icon = "✅" if pm_today else "⬜"
        st.markdown(f"""<div class='metric-card'>
          <div class='label'>🌙 PM Routine Today</div>
          <div style='font-size:2rem;margin:0.3rem 0'>{pm_icon}</div>
          <div class='sub'>{"Completed!" if pm_today else "Not done yet"}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # ── Streak heatmap (last 30 days) ─────────────────────────────────────
    st.markdown("<div class='section-title'>30-Day Consistency</div>", unsafe_allow_html=True)
    _render_heatmap(log)

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

    # ── Today's checklist ────────────────────────────────────────────────
    col_am, col_pm = st.columns(2)

    with col_am:
        st.markdown("""
        <div style='font-family:Cormorant Garamond,serif;font-size:1.5rem;font-weight:300;
             color:#2C1A24;margin-bottom:0.8rem'>🌅 Morning Routine</div>
        """, unsafe_allow_html=True)

        new_am_checked = set()
        for step in am_steps:
            sid = step["id"]
            checked = sid in am_checked
            result = st.checkbox(
                f"{step['icon']}  **{step['step']}** — {step['product']}",
                value=checked,
                key=f"am_{sid}_{today}"
            )
            if result:
                new_am_checked.add(sid)

        am_complete = len(new_am_checked) == len(am_steps)
        am_pct = int(len(new_am_checked) / len(am_steps) * 100) if am_steps else 0
        st.markdown(f"""
        <div style='background:white;border-radius:12px;padding:0.8rem 1rem;margin-top:0.8rem;
             box-shadow:0 2px 8px rgba(44,26,36,0.06)'>
          <div style='display:flex;justify-content:space-between;margin-bottom:0.4rem'>
            <span style='font-size:0.8rem;color:#A0788A'>Progress</span>
            <span style='font-size:0.8rem;font-weight:600;color:#C4617A'>{len(new_am_checked)}/{len(am_steps)}</span>
          </div>
          <div class='prog-bar-wrap'>
            <div class='prog-bar-fill' style='width:{am_pct}%;background:linear-gradient(90deg,#A8C5A0,#6B9B62)'></div>
          </div>
          {"<div style='text-align:center;color:#2D5A28;font-size:0.82rem;margin-top:0.4rem;font-weight:600'>✅ AM Routine Complete!</div>" if am_complete else ""}
        </div>""", unsafe_allow_html=True)

    with col_pm:
        st.markdown("""
        <div style='font-family:Cormorant Garamond,serif;font-size:1.5rem;font-weight:300;
             color:#2C1A24;margin-bottom:0.8rem'>🌙 Evening Routine</div>
        """, unsafe_allow_html=True)

        new_pm_checked = set()
        for step in pm_steps:
            sid = step["id"]
            checked = sid in pm_checked
            result = st.checkbox(
                f"{step['icon']}  **{step['step']}** — {step['product']}",
                value=checked,
                key=f"pm_{sid}_{today}"
            )
            if result:
                new_pm_checked.add(sid)

        pm_complete = len(new_pm_checked) == len(pm_steps)
        pm_pct = int(len(new_pm_checked) / len(pm_steps) * 100) if pm_steps else 0
        st.markdown(f"""
        <div style='background:white;border-radius:12px;padding:0.8rem 1rem;margin-top:0.8rem;
             box-shadow:0 2px 8px rgba(44,26,36,0.06)'>
          <div style='display:flex;justify-content:space-between;margin-bottom:0.4rem'>
            <span style='font-size:0.8rem;color:#A0788A'>Progress</span>
            <span style='font-size:0.8rem;font-weight:600;color:#C4617A'>{len(new_pm_checked)}/{len(pm_steps)}</span>
          </div>
          <div class='prog-bar-wrap'>
            <div class='prog-bar-fill' style='width:{pm_pct}%;background:linear-gradient(90deg,#C4B5E8,#8A72C8)'></div>
          </div>
          {"<div style='text-align:center;color:#4A3A7A;font-size:0.82rem;margin-top:0.4rem;font-weight:600'>✅ PM Routine Complete!</div>" if pm_complete else ""}
        </div>""", unsafe_allow_html=True)

    # Save checklist state
    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    if st.button("💾 Save Today's Progress", use_container_width=True):
        if today not in log:
            log[today] = {}
        log[today]["am_checked"] = list(new_am_checked)
        log[today]["pm_checked"] = list(new_pm_checked)
        log[today]["am_done"]    = am_complete
        log[today]["pm_done"]    = pm_complete
        data["log"] = log
        _save_routine(user, data)
        if am_complete and pm_complete:
            st.balloons()
            st.success("🌟 Full day complete! Your streak grows stronger.")
        else:
            st.success("Progress saved!")
        st.rerun()

    # ── Customise routine ────────────────────────────────────────────────
    with st.expander("✏️ Customise Your Routine Steps"):
        st.markdown("""
        <div style='font-size:0.85rem;color:#6B4A58;margin-bottom:1rem'>
          Edit your personal product names for each step. Changes are saved to your profile.
        </div>""", unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        new_am = []
        with c1:
            st.markdown("**🌅 Morning Steps**")
            for step in am_steps:
                new_prod = st.text_input(f"{step['icon']} {step['step']}", value=step["product"],
                                          key=f"edit_am_{step['id']}")
                new_am.append({**step, "product": new_prod})

        new_pm = []
        with c2:
            st.markdown("**🌙 Evening Steps**")
            for step in pm_steps:
                new_prod = st.text_input(f"{step['icon']} {step['step']}", value=step["product"],
                                          key=f"edit_pm_{step['id']}")
                new_pm.append({**step, "product": new_prod})

        if st.button("Save Custom Routine", key="save_custom"):
            data["custom_am"] = new_am
            data["custom_pm"] = new_pm
            _save_routine(user, data)
            st.success("Routine updated!")
            st.rerun()


def _calc_streak(log: dict) -> int:
    streak = 0
    check_date = date.today()
    while True:
        d = check_date.isoformat()
        entry = log.get(d, {})
        if entry.get("am_done") or entry.get("pm_done"):
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break
    return streak


def _render_heatmap(log: dict):
    today = date.today()
    cells = []
    for i in range(29, -1, -1):
        d = (today - timedelta(days=i)).isoformat()
        entry = log.get(d, {})
        am = entry.get("am_done", False)
        pm = entry.get("pm_done", False)
        if am and pm:
            color, label = "#A8C5A0", "Full"
        elif am or pm:
            color, label = "#F2B5C0", "Partial"
        else:
            color, label = "#F5F0F3", "None"
        day_label = (today - timedelta(days=i)).strftime("%d")
        cells.append((day_label, color, label))

    # Render 10 columns × 3 rows
    for row in range(3):
        cols = st.columns(10)
        for col_idx in range(10):
            cell_idx = row * 10 + col_idx
            if cell_idx < len(cells):
                day_lbl, bg, status = cells[cell_idx]
                with cols[col_idx]:
                    st.markdown(f"""
                    <div style='background:{bg};border-radius:8px;padding:0.4rem;
                         text-align:center;margin:2px' title='{status}'>
                      <div style='font-size:0.7rem;color:#6B4A58'>{day_lbl}</div>
                    </div>""", unsafe_allow_html=True)
