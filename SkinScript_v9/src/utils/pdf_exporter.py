"""
PDF Report Generator for SkinScript using fpdf2.
Generates a full skin health report as a downloadable PDF.
"""
from datetime import datetime
import io

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False


# ── colour palette ──────────────────────────────────────────────────────────
ROSE       = (232, 132, 154)
DEEP_ROSE  = (196,  97, 122)
BLUSH      = (242, 181, 192)
PETAL      = (250, 232, 237)
SAGE       = (168, 197, 160)
SAGE_LIGHT = (212, 234, 208)
AMBER      = (240, 201, 138)
AMBER_L    = (251, 240, 217)
LAVENDER   = (196, 181, 232)
LAV_LIGHT  = (237, 232, 250)
CREAM      = (253, 248, 245)
DARK       = ( 44,  26,  36)
MID        = (107,  74,  88)
LIGHT_TXT  = (160, 120, 138)
WHITE      = (255, 255, 255)


def generate_pdf_report(user: str, scan: dict, history: list) -> bytes:
    """Return PDF bytes for a skin scan report."""
    if not FPDF_AVAILABLE:
        raise ImportError("fpdf2 is not installed. Run: pip install fpdf2")

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_margins(15, 15, 15)

    shi    = scan.get("shi", 0)
    risk   = scan.get("risk", "Unknown")
    m      = scan.get("metrics", {})
    regions = scan.get("regions", {})

    try:
        dt = datetime.fromisoformat(scan.get("date", ""))
        date_str = dt.strftime("%B %d, %Y")
        time_str = dt.strftime("%I:%M %p")
    except Exception:
        date_str = "Unknown date"
        time_str = ""

    risk_color = SAGE if risk == "Low Risk" else AMBER if risk == "Medium Risk" else (232, 100, 100)

    # ── Header banner ─────────────────────────────────────────────────────
    pdf.set_fill_color(*PETAL)
    pdf.rect(0, 0, 210, 42, style="F")
    pdf.set_fill_color(*BLUSH)
    pdf.rect(0, 0, 210, 4, style="F")

    pdf.set_xy(15, 8)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(*DEEP_ROSE)
    pdf.cell(0, 10, "SkinScript", ln=False)

    pdf.set_xy(15, 20)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*MID)
    pdf.cell(0, 6, "Skin Intelligence Report", ln=True)

    pdf.set_xy(15, 28)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*LIGHT_TXT)
    pdf.cell(0, 6, f"Generated for {user.title()}  |  {date_str}  {time_str}", ln=True)

    pdf.set_y(50)

    # ── SHI Score circle (drawn as filled rect with text) ─────────────────
    shi_color = SAGE if shi >= 70 else AMBER if shi >= 40 else (232, 100, 100)
    pdf.set_fill_color(*shi_color)
    pdf.set_draw_color(*shi_color)
    # Circle approximation via rounded rect
    pdf.set_xy(75, 54)
    pdf.set_fill_color(*shi_color)
    pdf.rect(75, 54, 60, 60, style="F")

    pdf.set_xy(75, 66)
    pdf.set_font("Helvetica", "B", 36)
    pdf.set_text_color(*WHITE)
    pdf.cell(60, 14, str(shi), align="C", ln=True)

    pdf.set_xy(75, 82)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(60, 6, "SKIN HEALTH INDEX", align="C", ln=True)

    pdf.set_xy(75, 90)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(60, 6, "out of 100", align="C", ln=True)

    # Risk badge
    pdf.set_xy(75, 120)
    pdf.set_fill_color(*risk_color)
    pdf.set_text_color(*WHITE)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(60, 8, risk, align="C", fill=True, ln=True)

    pdf.set_y(130)

    # ── Metrics row ───────────────────────────────────────────────────────
    _section_title(pdf, "Skin Metrics")
    labels = ["Brightness", "Redness", "Texture", "Acne Score"]
    keys   = ["brightness", "redness", "texture", "acne"]
    colors = [LAVENDER, ROSE, AMBER, SAGE]
    x_start = 15
    box_w   = 42

    for i, (lbl, key, col) in enumerate(zip(labels, keys, colors)):
        val = m.get(key, 0)
        x = x_start + i * (box_w + 3)
        pdf.set_fill_color(*LAV_LIGHT if col == LAVENDER else
                            PETAL if col == ROSE else
                            AMBER_L if col == AMBER else SAGE_LIGHT)
        pdf.rect(x, pdf.get_y(), box_w, 22, style="F")
        pdf.set_xy(x, pdf.get_y() + 3)
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(*DARK)
        pdf.cell(box_w, 8, f"{val:.0f}", align="C", ln=False)
        pdf.set_xy(x, pdf.get_y() + 9)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(*LIGHT_TXT)
        pdf.cell(box_w, 5, lbl.upper(), align="C", ln=False)

    pdf.set_y(pdf.get_y() + 28)

    # ── Region Analysis ───────────────────────────────────────────────────
    _section_title(pdf, "Region Analysis")
    region_defs = [
        ("forehead",    "Forehead"),
        ("left_cheek",  "Left Cheek"),
        ("right_cheek", "Right Cheek"),
        ("chin",        "Chin"),
    ]
    rbox_w = 42
    y_reg  = pdf.get_y()

    for i, (key, label) in enumerate(region_defs):
        r     = regions.get(key, {})
        score = r.get("score", 0)
        red   = r.get("redness", 0)
        tex   = r.get("texture", 0)
        rcol  = SAGE if score >= 70 else AMBER if score >= 40 else (232, 100, 100)
        x     = 15 + i * (rbox_w + 3)

        pdf.set_fill_color(*CREAM)
        pdf.rect(x, y_reg, rbox_w, 30, style="F")
        pdf.set_fill_color(*rcol)
        pdf.rect(x, y_reg, rbox_w, 4, style="F")

        pdf.set_xy(x, y_reg + 6)
        pdf.set_font("Helvetica", "B", 7)
        pdf.set_text_color(*LIGHT_TXT)
        pdf.cell(rbox_w, 4, label.upper(), align="C", ln=False)

        pdf.set_xy(x, y_reg + 11)
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_text_color(*DARK)
        pdf.cell(rbox_w, 8, str(score), align="C", ln=False)

        pdf.set_xy(x, y_reg + 20)
        pdf.set_font("Helvetica", "", 6.5)
        pdf.set_text_color(*LIGHT_TXT)
        pdf.cell(rbox_w, 4, f"Redness {red:.0f}%  |  Texture {tex:.0f}", align="C", ln=False)

    pdf.set_y(y_reg + 36)

    # ── Progress History ──────────────────────────────────────────────────
    if len(history) > 1:
        _section_title(pdf, "Scan History")
        pdf.set_font("Helvetica", "", 8)
        col_w = [60, 35, 35, 50]
        headers = ["Date", "SHI Score", "Risk Level", "Change"]
        pdf.set_fill_color(*PETAL)
        for j, (hdr, cw) in enumerate(zip(headers, col_w)):
            pdf.set_text_color(*DEEP_ROSE)
            pdf.set_font("Helvetica", "B", 8)
            pdf.cell(cw, 7, hdr, border=0, fill=True, align="C")
        pdf.ln()

        for idx, h in enumerate(history[-8:]):
            try:
                hdt = datetime.fromisoformat(h.get("date", ""))
                hdate = hdt.strftime("%b %d, %Y")
            except Exception:
                hdate = "-"
            hshi  = h.get("shi", 0)
            hrisk = h.get("risk", "-")
            if idx > 0:
                prev_shi = history[max(0, len(history) - 8 + idx - 1)].get("shi", hshi)
                chg = hshi - prev_shi
                chg_str = f"+{chg}" if chg >= 0 else str(chg)
            else:
                chg_str = "-"

            rcol_ = SAGE_LIGHT if hrisk == "Low Risk" else AMBER_L if hrisk == "Medium Risk" else (250, 213, 213)
            pdf.set_fill_color(248, 244, 246)
            pdf.set_text_color(*DARK)
            pdf.set_font("Helvetica", "", 8)
            pdf.cell(col_w[0], 6, hdate, align="C", fill=True)
            pdf.cell(col_w[1], 6, str(hshi), align="C", fill=True)
            pdf.set_fill_color(*rcol_)
            pdf.cell(col_w[2], 6, hrisk, align="C", fill=True)
            pdf.set_fill_color(248, 244, 246)
            chg_val = int(chg_str.replace("+","")) if chg_str != "-" else 0
            pdf.set_text_color(*(45, 90, 40) if chg_val >= 0 else (139, 32, 32))
            pdf.cell(col_w[3], 6, chg_str, align="C", fill=True)
            pdf.set_text_color(*DARK)
            pdf.ln()

        pdf.ln(3)

    # ── Recommendations summary ────────────────────────────────────────────
    _section_title(pdf, "Top Recommendations")
    recs_by_risk = {
        "Low Risk": [
            ("-", "Maintain consistency - your routine is working well."),
            ("-", "Add SPF 50 every morning as your last step."),
            ("-", "Consider a light retinol (0.025%) to maintain skin quality."),
        ],
        "Medium Risk": [
            ("!", "Boost hydration with Hyaluronic Acid or Sodium Hyaluronate."),
            ("!", "Introduce Niacinamide 5-10% to address redness and pores."),
            ("!", "Use a gentle BHA 2-3x/week if acne is a concern."),
        ],
        "High Risk": [
            ("!", "Strip back to basics: cleanser, moisturiser, SPF only."),
            ("!", "Avoid actives (acids, retinol) until skin stabilises."),
            ("!", "Focus on barrier repair with Ceramides and Centella Asiatica."),
        ],
    }
    tips = recs_by_risk.get(risk, recs_by_risk["Medium Risk"])
    for icon, tip in tips:
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*DEEP_ROSE)
        pdf.cell(8, 6, icon)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*DARK)
        pdf.multi_cell(0, 6, tip)
    pdf.ln(2)

    # ── Footer ────────────────────────────────────────────────────────────
    pdf.set_y(-18)
    pdf.set_fill_color(*PETAL)
    pdf.rect(0, pdf.get_y(), 210, 18, style="F")
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(*LIGHT_TXT)
    pdf.cell(0, 8,
             "SkinScript - Skin Intelligence  |  This report is for informational purposes only and does not constitute medical advice.",
             align="C")

    return bytes(pdf.output())


def _section_title(pdf: "FPDF", title: str):
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*DEEP_ROSE)
    pdf.cell(0, 8, title, ln=True)
    pdf.set_draw_color(*BLUSH)
    pdf.set_line_width(0.5)
    x = pdf.get_x()
    y = pdf.get_y()
    pdf.line(15, y, 195, y)
    pdf.set_y(y + 4)
    pdf.set_text_color(*DARK)
