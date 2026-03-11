import streamlit as st

def render_notifications(shi, delta, velocity, plateau, risk):
    """Render smart contextual notifications based on skin data"""
    notifs = []

    # SHI-based
    if shi >= 80:
        notifs.append(("success", "✨", "Your skin is glowing! SHI score above 80 — you're in excellent shape."))
    elif shi >= 70:
        notifs.append(("success", "🌟", "Your skin health is great! Keep your current routine consistent."))
    elif shi >= 55:
        notifs.append(("info", "🌸", "Your skin is doing well. Small tweaks to hydration can push you to the next level."))
    elif shi >= 40:
        notifs.append(("warning", "💧", "Your skin looks slightly dehydrated. Consider adding a Hyaluronic Acid serum to your routine."))
    else:
        notifs.append(("warning", "⚠️", "Your skin needs attention. Simplify your routine and focus on barrier repair."))

    # Delta
    if delta > 8:
        notifs.append(("success", "📈", f"Wow — your skin improved by {delta} points! Your routine is paying off beautifully."))
    elif delta > 3:
        notifs.append(("success", "🌱", f"Your skin health improved by {delta} points this week. Keep going!"))
    elif delta < -8:
        notifs.append(("warning", "📉", f"Your SHI dropped {abs(delta)} points. Consider reviewing any new products or stressors."))
    elif delta < -3:
        notifs.append(("info", "🌙", "A slight dip in your skin score. Rest, hydration, and a gentle routine can help."))

    # Velocity
    if velocity > 2:
        notifs.append(("success", "🚀", "Your skin healing velocity is accelerating — amazing progress!"))
    elif velocity < -2:
        notifs.append(("warning", "🌡️", "Healing velocity is slowing down. Your skin may need a routine refresh."))

    # Plateau
    if plateau:
        notifs.append(("warning", "⚠️", "Your skin progress has plateaued. Consider adjusting your skincare routine or consulting a dermatologist."))

    # Risk
    if risk == "High Risk":
        notifs.append(("warning", "🌡️", "High risk level detected. Focus on gentle, barrier-repairing ingredients only."))

    # Style map
    style_map = {
        "success": ("background:#D4EAD0;color:#2D5A28;border-left:4px solid #A8C5A0;", ),
        "warning": ("background:#FBF0D9;color:#7A5C20;border-left:4px solid #F0C98A;", ),
        "info":    ("background:#EDE8FA;color:#4A3A7A;border-left:4px solid #C4B5E8;", ),
    }

    for kind, icon, text in notifs:
        style = style_map.get(kind, style_map["info"])[0]
        st.markdown(f"""
        <div style='{style}border-radius:14px;padding:0.9rem 1.3rem;margin:0.5rem 0;
             display:flex;align-items:center;gap:0.9rem;font-size:0.88rem;line-height:1.5;
             animation: slideIn 0.4s ease'>
          <span style='font-size:1.3rem'>{icon}</span>
          <span>{text}</span>
        </div>
        """, unsafe_allow_html=True)
