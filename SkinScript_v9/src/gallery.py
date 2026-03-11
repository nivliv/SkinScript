"""
Progress Photos Gallery — visual grid of saved scan images with SHI badge overlays.
"""
import streamlit as st
from src.utils.data_manager import load_user_history
from datetime import datetime
from pathlib import Path
from PIL import Image
import os

def gallery_page(user: str):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Visual Journey
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Progress Gallery
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          Your skin transformation over time — every scan photo in one place
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    history = load_user_history(user)

    if not history:
        _empty_state()
        return

    # Scans with photos vs without
    with_photos    = [h for h in history if h.get("image_path") and os.path.exists(h["image_path"])]
    without_photos = [h for h in history if not (h.get("image_path") and os.path.exists(h.get("image_path","")))]

    # ── Summary ───────────────────────────────────────────────────────────
    total_scans  = len(history)
    photo_count  = len(with_photos)
    shi_scores   = [h["shi"] for h in history]
    best_shi     = max(shi_scores)
    improvement  = shi_scores[-1] - shi_scores[0] if len(shi_scores) > 1 else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class='metric-card'><div class='label'>📸 Photos Saved</div>
          <div class='value'>{photo_count}</div><div class='sub'>of {total_scans} total scans</div></div>""",
          unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class='metric-card'><div class='label'>🏆 Best SHI</div>
          <div class='value' style='color:#2D5A28'>{best_shi}</div><div class='sub'>personal best</div></div>""",
          unsafe_allow_html=True)
    with c3:
        imp_color = "#2D5A28" if improvement >= 0 else "#8B2020"
        st.markdown(f"""<div class='metric-card'><div class='label'>📈 Overall Progress</div>
          <div class='value' style='color:{imp_color}'>{improvement:+d}</div><div class='sub'>SHI points</div></div>""",
          unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class='metric-card'><div class='label'>📅 First Scan</div>
          <div style='font-size:1rem;font-weight:500;color:#2C1A24;margin:0.3rem 0'>{_fmt_short(history[0].get("date",""))}</div>
          <div class='sub'>journey started</div></div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # ── Photo grid ────────────────────────────────────────────────────────
    if with_photos:
        st.markdown("<div class='section-title'>📸 Saved Photos</div>", unsafe_allow_html=True)
        st.markdown("""
        <div style='font-size:0.82rem;color:#A0788A;margin-bottom:1rem'>
          Each card shows the photo with its SHI score from that scan date.
        </div>""", unsafe_allow_html=True)

        cols_per_row = 3
        for i in range(0, len(with_photos), cols_per_row):
            cols = st.columns(cols_per_row)
            for j in range(cols_per_row):
                idx = i + j
                if idx < len(with_photos):
                    scan = with_photos[idx]
                    with cols[j]:
                        _render_photo_card(scan)

    else:
        st.markdown("""
        <div style='background:#FAE8ED;border-radius:16px;padding:1.5rem;margin-bottom:1.5rem;
             text-align:center'>
          <div style='font-size:1.5rem;margin-bottom:0.4rem'>📸</div>
          <div style='font-size:0.9rem;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
            No photos saved yet
          </div>
          <div style='font-size:0.82rem;color:#A0788A'>
            When you analyse a skin photo and click "Save This Scan", the image will appear here.
          </div>
        </div>""", unsafe_allow_html=True)

    # ── Text-only scans (no photo) ────────────────────────────────────────
    if without_photos:
        with st.expander(f"📋 {len(without_photos)} scan(s) without saved photos"):
            for scan in without_photos:
                shi   = scan.get("shi", 0)
                risk  = scan.get("risk", "Unknown")
                color = "#2D5A28" if risk == "Low Risk" else "#7A5C20" if risk == "Medium Risk" else "#8B2020"
                bg    = "#D4EAD0" if risk == "Low Risk" else "#FBF0D9" if risk == "Medium Risk" else "#FAD5D5"
                st.markdown(f"""
                <div style='background:white;border-radius:12px;padding:1rem 1.4rem;margin:0.4rem 0;
                     box-shadow:0 2px 8px rgba(44,26,36,0.07);
                     display:flex;align-items:center;justify-content:space-between'>
                  <div style='font-size:0.85rem;color:#6B4A58'>{_fmt_long(scan.get("date",""))}</div>
                  <div style='display:flex;align-items:center;gap:1rem'>
                    <div style='font-family:Cormorant Garamond,serif;font-size:1.8rem;color:#2C1A24'>{shi}</div>
                    <span style='background:{bg};color:{color};padding:0.2rem 0.7rem;
                         border-radius:999px;font-size:0.78rem;font-weight:600'>{risk}</span>
                  </div>
                </div>""", unsafe_allow_html=True)

    # ── First vs Latest comparison ─────────────────────────────────────────
    if len(with_photos) >= 2:
        st.markdown("<div class='section-title'>🔄 First vs Latest</div>", unsafe_allow_html=True)
        col1, col_mid, col2 = st.columns([5, 1, 5])
        with col1:
            _render_photo_card(with_photos[0], label="First Scan")
        with col_mid:
            st.markdown("""
            <div style='display:flex;align-items:center;justify-content:center;
                 height:100%;padding-top:5rem;font-size:1.3rem;color:#E8849A'>→</div>""",
            unsafe_allow_html=True)
        with col2:
            _render_photo_card(with_photos[-1], label="Latest Scan")


def _render_photo_card(scan: dict, label: str = None):
    shi   = scan.get("shi", 0)
    risk  = scan.get("risk", "Unknown")
    date  = _fmt_short(scan.get("date", ""))
    path  = scan.get("image_path", "")
    color = "#2D5A28" if shi >= 70 else "#7A5C20" if shi >= 40 else "#8B2020"
    bg    = "#D4EAD0" if risk == "Low Risk" else "#FBF0D9" if risk == "Medium Risk" else "#FAD5D5"

    if label:
        st.markdown(f"""
        <div style='text-align:center;font-size:0.75rem;text-transform:uppercase;
             letter-spacing:1.5px;color:#A0788A;margin-bottom:0.4rem'>{label}</div>""",
        unsafe_allow_html=True)

    # Show image
    try:
        img = Image.open(path)
        st.image(img, use_container_width=True)
    except Exception:
        st.markdown("""
        <div style='background:#FAE8ED;border-radius:16px;padding:2rem;text-align:center;
             margin-bottom:0.5rem'>
          <div style='font-size:2rem;opacity:0.4'>🖼️</div>
          <div style='font-size:0.78rem;color:#A0788A'>Image not found</div>
        </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div style='background:white;border-radius:12px;padding:0.8rem;text-align:center;
         box-shadow:0 2px 8px rgba(44,26,36,0.07);margin-top:4px;margin-bottom:0.8rem'>
      <div style='font-size:0.7rem;color:#A0788A;margin-bottom:0.2rem'>{date}</div>
      <div style='font-family:Cormorant Garamond,serif;font-size:2rem;
           font-weight:300;color:{color}'>{shi}</div>
      <span style='background:{bg};color:{color};padding:0.2rem 0.7rem;
           border-radius:999px;font-size:0.75rem;font-weight:600'>{risk}</span>
    </div>""", unsafe_allow_html=True)


def _empty_state():
    st.markdown("""
    <div style='background:white;border-radius:20px;padding:3rem;text-align:center;
         box-shadow:0 2px 16px rgba(44,26,36,0.08);margin-top:2rem'>
      <div style='font-size:4rem;margin-bottom:1rem'>🖼️</div>
      <div style='font-family:Cormorant Garamond,serif;font-size:1.8rem;font-weight:300;color:#A0788A'>
        No scans yet
      </div>
      <div style='color:#C4B5C0;font-size:0.9rem;margin-top:0.5rem'>
        Analyse your skin and save scans to build your progress gallery.
      </div>
    </div>""", unsafe_allow_html=True)


def _fmt_short(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso).strftime("%b %d, %Y")
    except Exception:
        return iso[:10] if iso else "—"


def _fmt_long(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso).strftime("%B %d, %Y at %I:%M %p")
    except Exception:
        return iso
