import streamlit as st
from PIL import Image
import io
import os
from datetime import datetime
from src.utils.skin_analyzer import analyze_skin_image
from src.utils.data_manager import save_scan, load_user_history
try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False

def analyze_page(user):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Skin Intelligence
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Skin Analysis
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          Upload a frontal face photo for your personalised Skin Health Index and region-by-region report
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.6])

    with col1:
        st.markdown("""
        <div style='background:white;border-radius:20px;padding:1.8rem;
             box-shadow:0 2px 16px rgba(44,26,36,0.08)'>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.4rem;
               color:#2C1A24;margin-bottom:1rem'>Upload Your Photo</div>
          <div style='background:#FAE8ED;border-radius:12px;padding:1rem;
               margin-bottom:1rem;font-size:0.83rem;color:#6B4A58;line-height:1.8'>
            📌 <b>For best analysis results:</b><br>
            • Face camera directly (frontal pose)<br>
            • Use natural / even lighting<br>
            • Remove makeup if possible<br>
            • No glasses or hair covering face<br>
            • One face per photo (group photos rejected)<br>
            • JPEG or PNG format only
          </div>
        """, unsafe_allow_html=True)

        uploaded = st.file_uploader("Choose face image", type=["jpg", "jpeg", "png"],
                                     label_visibility="collapsed")

        if uploaded:
            img = Image.open(uploaded)
            st.image(img, caption="Uploaded Image", use_container_width=True)

    with col2:
        if uploaded:
            with st.spinner("🔬 Analysing your skin..."):
                img_bytes = uploaded.getvalue()
                result = analyze_skin_image(img_bytes)

            if result["success"]:
                shi = result["shi"]
                risk = result["risk"]
                regions = result["regions"]
                metrics = result["metrics"]
                cnn = result.get("cnn_acne", {})
                pores = result.get("pore_analysis", {})

                # ── SHI Score Card ─────────────────────────────────────────
                color = "#2D5A28" if risk == "Low Risk" else "#7A5C20" if risk == "Medium Risk" else "#8B2020"
                bg = "#D4EAD0" if risk == "Low Risk" else "#FBF0D9" if risk == "Medium Risk" else "#FAD5D5"
                shi_gradient = ("linear-gradient(135deg,#A8C5A0,#6B9B62)" if shi>=70 else
                               "linear-gradient(135deg,#F0C98A,#C4956A)" if shi>=40 else
                               "linear-gradient(135deg,#F2B5C0,#C4617A)")

                st.markdown(f"""
                <div style='background:white;border-radius:20px;padding:2rem;
                     box-shadow:0 2px 16px rgba(44,26,36,0.08);margin-bottom:1.2rem'>
                  <div style='display:flex;align-items:center;gap:2rem'>
                    <div style='text-align:center;flex-shrink:0'>
                      <div style='font-family:Cormorant Garamond,serif;font-size:0.95rem;
                           color:#A0788A;margin-bottom:0.6rem'>Skin Health Index</div>
                      <div style='background:{shi_gradient};width:120px;height:120px;
                           border-radius:50%;display:flex;flex-direction:column;align-items:center;
                           justify-content:center;box-shadow:0 8px 32px rgba(196,97,122,0.3)'>
                        <div style='font-family:Cormorant Garamond,serif;font-size:3rem;
                             font-weight:300;color:white;line-height:1'>{shi}</div>
                        <div style='font-size:0.65rem;color:rgba(255,255,255,0.8);letter-spacing:1px'>/100</div>
                      </div>
                      <div style='margin-top:0.8rem'>
                        <span style='background:{bg};color:{color};padding:0.4rem 1rem;
                             border-radius:999px;font-size:0.82rem;font-weight:600'>{risk}</span>
                      </div>
                    </div>
                    <div style='flex:1'>
                      <div style='display:grid;grid-template-columns:1fr 1fr;gap:0.7rem'>
                        <div style='background:#FAE8ED;border-radius:12px;padding:0.9rem;text-align:center'>
                          <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A;margin-bottom:0.2rem'>Brightness</div>
                          <div style='font-family:Cormorant Garamond,serif;font-size:1.7rem;color:#2C1A24'>{metrics["brightness"]:.0f}</div>
                        </div>
                        <div style='background:#FAE8ED;border-radius:12px;padding:0.9rem;text-align:center'>
                          <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A;margin-bottom:0.2rem'>Redness</div>
                          <div style='font-family:Cormorant Garamond,serif;font-size:1.7rem;color:#2C1A24'>{metrics["redness"]:.0f}%</div>
                        </div>
                        <div style='background:#EDE8FA;border-radius:12px;padding:0.9rem;text-align:center'>
                          <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A;margin-bottom:0.2rem'>Texture</div>
                          <div style='font-family:Cormorant Garamond,serif;font-size:1.7rem;color:#2C1A24'>{metrics["texture"]:.0f}</div>
                        </div>
                        <div style='background:#D4EAD0;border-radius:12px;padding:0.9rem;text-align:center'>
                          <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A;margin-bottom:0.2rem'>Acne Score</div>
                          <div style='font-family:Cormorant Garamond,serif;font-size:1.7rem;color:#2C1A24'>{metrics["acne"]:.0f}</div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                # ── CNN Acne Classification Card ───────────────────────────
                if cnn:
                    lesions_html = "".join([
                        f"<span style='background:rgba(255,255,255,0.3);border-radius:20px;padding:3px 10px;margin:2px;font-size:0.78rem;display:inline-block'>{l}</span>"
                        for l in cnn.get("lesion_types", [])
                    ]) or "<span style='opacity:0.7;font-size:0.85rem'>No active lesions detected</span>"

                    st.markdown(f"""
                    <div style='background:linear-gradient(135deg,{cnn["bg"]},{cnn["bg"]}DD);
                         border-left:5px solid {cnn["color"]};border-radius:16px;
                         padding:1.4rem 1.6rem;margin-bottom:1.2rem'>
                      <div style='display:flex;align-items:center;justify-content:space-between;margin-bottom:0.8rem'>
                        <div>
                          <div style='font-size:0.7rem;text-transform:uppercase;letter-spacing:1.5px;
                               color:#6B4A58;margin-bottom:0.2rem'>🤖 CNN Acne Classification</div>
                          <div style='font-family:Cormorant Garamond,serif;font-size:1.8rem;
                               color:{cnn["color"]};font-weight:400'>
                            {cnn["icon"]} {cnn["level"]} Acne
                          </div>
                        </div>
                        <div style='text-align:right'>
                          <div style='font-size:0.7rem;color:#A0788A;text-transform:uppercase;letter-spacing:1px'>Confidence</div>
                          <div style='font-family:Cormorant Garamond,serif;font-size:2rem;color:{cnn["color"]}'>{cnn["confidence"]}%</div>
                        </div>
                      </div>
                      <div style='margin-bottom:0.6rem;font-size:0.8rem;color:#6B4A58;font-weight:500'>Detected lesion types:</div>
                      <div style='margin-bottom:0.8rem'>{lesions_html}</div>
                      <div style='font-size:0.8rem;color:#6B4A58'>
                        ⚕️ <b>Treatment urgency:</b> {cnn.get("treatment_urgency","Low")}
                      </div>
                      {f'<div style="margin-top:0.5rem;background:#FAD5D5;border-radius:8px;padding:0.5rem 0.8rem;font-size:0.8rem;color:#8B2020;font-weight:600">⚠️ Dermatologist consultation recommended</div>' if cnn.get("dermatologist_needed") else ""}
                    </div>
                    """, unsafe_allow_html=True)

                # ── Pore Analysis Card ─────────────────────────────────────
                if pores:
                    st.markdown(f"""
                    <div style='background:white;border-radius:14px;padding:1.2rem 1.6rem;
                         box-shadow:0 2px 12px rgba(44,26,36,0.08);margin-bottom:1.2rem;
                         display:flex;gap:2rem;align-items:center'>
                      <div style='text-align:center'>
                        <div style='font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>Pores</div>
                        <div style='font-family:Cormorant Garamond,serif;font-size:2rem;color:#2C1A24'>{pores.get("pore_count",0)}</div>
                        <div style='font-size:0.75rem;color:#A0788A'>{pores.get("pore_severity","Normal")}</div>
                      </div>
                      <div style='width:1px;background:#FAE8ED;height:50px'></div>
                      <div style='text-align:center'>
                        <div style='font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>Blackheads</div>
                        <div style='font-family:Cormorant Garamond,serif;font-size:2rem;color:#2C1A24'>{pores.get("blackhead_count",0)}</div>
                        <div style='font-size:0.75rem;color:#A0788A'>Detected</div>
                      </div>
                      <div style='width:1px;background:#FAE8ED;height:50px'></div>
                      <div style='flex:1;font-size:0.82rem;color:#6B4A58;line-height:1.6'>
                        🔬 Pore density and blackhead distribution analysis
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                # ── Region Breakdown ───────────────────────────────────────
                st.markdown("<div class='section-title'>Region Analysis</div>", unsafe_allow_html=True)
                rcols = st.columns(4)
                for i, (key, label) in enumerate([("forehead","Forehead"),("left_cheek","L. Cheek"),
                                                   ("right_cheek","R. Cheek"),("chin","Chin")]):
                    r = regions.get(key, {})
                    score = r.get("score", 0)
                    rcolor = "#2D5A28" if score>=70 else "#7A5C20" if score>=40 else "#8B2020"
                    with rcols[i]:
                        st.markdown(f"""
                        <div class='region-card'>
                          <div class='region-name'>{label}</div>
                          <div class='region-score' style='color:{rcolor}'>{score}</div>
                          <div style='font-size:0.72rem;color:#A0788A;margin-top:0.4rem'>
                            🔴 {r.get("redness",0):.0f}% redness<br>
                            〰️ {r.get("texture",0):.1f} texture<br>
                            ⚪ {r.get("acne",0):.0f} acne
                          </div>
                        </div>""", unsafe_allow_html=True)

                st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

                # ── Save Scan ──────────────────────────────────────────────
                if st.button("💾 Save This Scan to History", use_container_width=True):
                    os.makedirs(f"uploads/images/{user}", exist_ok=True)
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    img_path = f"uploads/images/{user}/{ts}.jpg"
                    img = Image.open(io.BytesIO(img_bytes))
                    if img.mode in ("RGBA", "P", "LA", "L"):
                        img = img.convert("RGB")
                    img.save(img_path, "JPEG", quality=90)

                    scan_data = {
                        "date": datetime.now().isoformat(),
                        "shi": shi,
                        "risk": risk,
                        "regions": regions,
                        "metrics": metrics,
                        "image_path": img_path,
                    }
                    if cnn:
                        scan_data["cnn_acne"] = {
                            "level": cnn["level"],
                            "score": cnn["score"],
                            "confidence": cnn["confidence"],
                        }
                    if pores:
                        scan_data["pore_analysis"] = pores

                    save_scan(user, scan_data)
                    st.success("✅ Scan saved! View it in your History.")

            else:
                st.markdown(f"""
                <div style='background:#FAD5D5;border-radius:16px;padding:1.5rem;text-align:center'>
                  <div style='font-size:2rem;margin-bottom:0.5rem'>❌</div>
                  <div style='font-weight:600;color:#8B2020;margin-bottom:0.3rem'>Analysis Failed</div>
                  <div style='color:#6B2020;font-size:0.9rem'>{result.get("error","Could not process image.")}</div>
                  <div style='font-size:0.83rem;color:#8B2020;margin-top:0.8rem;line-height:1.6'>
                    Please upload a clear, well-lit frontal face photo with exactly one face visible.
                  </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='background:white;border-radius:20px;padding:3rem;text-align:center;
                 box-shadow:0 2px 16px rgba(44,26,36,0.08);min-height:420px;
                 display:flex;flex-direction:column;align-items:center;justify-content:center'>
              <div style='font-size:4rem;margin-bottom:1rem;opacity:0.4'>🔬</div>
              <div style='font-family:Cormorant Garamond,serif;font-size:1.6rem;font-weight:300;
                   color:#A0788A;margin-bottom:0.5rem'>Ready to Analyze</div>
              <div style='color:#C4B5C0;font-size:0.88rem;max-width:300px;line-height:1.7'>
                Upload a frontal face photo to receive your personalised Skin Health Index,
                acne severity classification, and region-by-region skin report
              </div>
            </div>
            """, unsafe_allow_html=True)

