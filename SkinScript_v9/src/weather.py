"""
Weather-Based Skin Tips — uses the free Open-Meteo API (no key required)
and ip-api.com for automatic location detection.
"""
import streamlit as st
import requests
from datetime import datetime

# WMO weather code → description
WMO_CODES = {
    0: ("Clear sky", "☀️"), 1: ("Mostly clear", "🌤️"), 2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"), 45: ("Foggy", "🌫️"), 48: ("Icy fog", "🌫️"),
    51: ("Light drizzle", "🌦️"), 53: ("Drizzle", "🌦️"), 55: ("Heavy drizzle", "🌧️"),
    61: ("Light rain", "🌧️"), 63: ("Rain", "🌧️"), 65: ("Heavy rain", "🌧️"),
    71: ("Light snow", "🌨️"), 73: ("Snow", "❄️"), 75: ("Heavy snow", "❄️"),
    80: ("Rain showers", "🌦️"), 81: ("Showers", "🌧️"), 82: ("Violent showers", "⛈️"),
    95: ("Thunderstorm", "⛈️"), 96: ("Hail storm", "⛈️"), 99: ("Heavy hail", "⛈️"),
}


@st.cache_data(ttl=1800)  # cache 30 minutes
def get_location_by_ip() -> dict:
    try:
        r = requests.get("http://ip-api.com/json/?fields=city,country,lat,lon", timeout=5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {"city": "Unknown", "country": "", "lat": 17.38, "lon": 78.46}  # default Hyderabad


@st.cache_data(ttl=1800)
def get_weather(lat: float, lon: float) -> dict:
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,relative_humidity_2m,precipitation,weather_code,uv_index,wind_speed_10m"
        f"&hourly=uv_index&forecast_days=1"
        f"&timezone=auto"
    )
    try:
        r = requests.get(url, timeout=8)
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        return {"error": str(e)}
    return {}


def _skin_tips_from_weather(temp: float, humidity: float, uv: float, weather_code: int) -> list:
    tips = []

    # UV tips
    if uv >= 8:
        tips.append({"icon": "🔴", "category": "UV Protection", "level": "Extreme",
            "tip": "UV index is extreme today! Reapply SPF 50 every 90 minutes, wear a hat, and minimise outdoor time between 10am–4pm."})
    elif uv >= 6:
        tips.append({"icon": "🟠", "category": "UV Protection", "level": "High",
            "tip": "High UV today. SPF 50 is essential — apply 20 minutes before going out and reapply every 2 hours."})
    elif uv >= 3:
        tips.append({"icon": "🟡", "category": "UV Protection", "level": "Moderate",
            "tip": "Moderate UV exposure. Don't skip your SPF — UV damage accumulates even on cloudy days."})
    else:
        tips.append({"icon": "🟢", "category": "UV Protection", "level": "Low",
            "tip": "Low UV today, but SPF is still recommended as UV rays can penetrate windows and clouds."})

    # Humidity tips
    if humidity < 30:
        tips.append({"icon": "🌵", "category": "Hydration Alert", "level": "Very Dry Air",
            "tip": "Air is very dry today — your skin will lose moisture faster. Layer Hyaluronic Acid on damp skin, then seal with a heavier moisturiser."})
    elif humidity < 50:
        tips.append({"icon": "💧", "category": "Hydration", "level": "Dry Air",
            "tip": "Moderate dryness today. Make sure to apply moisturiser while skin is still slightly damp to lock in hydration."})
    elif humidity > 80:
        tips.append({"icon": "💦", "category": "Humidity", "level": "Very Humid",
            "tip": "Very high humidity today — skin may feel oilier than usual. Switch to a lightweight gel moisturiser and blotting papers."})
    elif humidity > 65:
        tips.append({"icon": "🌊", "category": "Humidity", "level": "Humid",
            "tip": "High humidity. Your skin may need lighter products today. A water-based serum instead of a heavier cream works well."})
    else:
        tips.append({"icon": "✅", "category": "Humidity", "level": "Ideal",
            "tip": "Humidity is ideal for your skin today! Great conditions for applying serums and treatments."})

    # Temperature tips
    if temp < 5:
        tips.append({"icon": "🥶", "category": "Cold Weather Care", "level": "Very Cold",
            "tip": "Freezing temperatures can break down your skin barrier. Use a rich, occlusive moisturiser and consider a facial oil to lock in warmth."})
    elif temp < 15:
        tips.append({"icon": "🧥", "category": "Cold Weather", "level": "Cold",
            "tip": "Cold air can strip moisture. Add a nourishing facial oil or balm on top of your usual moisturiser today."})
    elif temp > 35:
        tips.append({"icon": "🌡️", "category": "Heat Alert", "level": "Very Hot",
            "tip": "Very hot today — excessive sweating can clog pores. Cleanse gently after sweating and use a lighter moisturiser."})
    elif temp > 28:
        tips.append({"icon": "☀️", "category": "Warm Weather", "level": "Warm",
            "tip": "Warm day ahead. Use a lightweight, non-comedogenic moisturiser. Blotting papers can help manage midday shine."})

    # Rain / precipitation
    if weather_code in [61, 63, 65, 80, 81, 82, 95]:
        tips.append({"icon": "🌧️", "category": "Rain Day", "level": "Rainy",
            "tip": "Rainy day! Rain can strip sunscreen faster. Reapply after being outdoors. Indoor humidity spikes can also make skin feel more hydrated."})

    return tips


def weather_page(user: str):
    st.markdown("""
    <div class='skin-header'>
      <div style='position:relative;z-index:1'>
        <div style='font-size:0.8rem;text-transform:uppercase;letter-spacing:2px;color:#C4617A;font-weight:600;margin-bottom:0.3rem'>
          Live Conditions
        </div>
        <h1 style='font-family:Cormorant Garamond,serif;font-size:2.5rem;font-weight:300;color:#2C1A24;margin:0'>
          Weather Skin Tips
        </h1>
        <p style='color:#6B4A58;margin:0.3rem 0 0;font-size:0.95rem'>
          Real-time skincare advice based on today's weather conditions
        </p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Location override
    with st.expander("📍 Change Location"):
        col1, col2 = st.columns(2)
        with col1:
            lat_input = st.number_input("Latitude", value=17.38, format="%.4f")
        with col2:
            lon_input = st.number_input("Longitude", value=78.46, format="%.4f")
        city_input = st.text_input("City Name (display only)", value="Hyderabad, IN")
        if st.button("Update Location"):
            st.session_state.weather_lat  = lat_input
            st.session_state.weather_lon  = lon_input
            st.session_state.weather_city = city_input
            st.cache_data.clear()
            st.rerun()

    # Get location
    if "weather_lat" not in st.session_state:
        with st.spinner("📍 Detecting your location..."):
            loc = get_location_by_ip()
            st.session_state.weather_lat  = loc.get("lat", 17.38)
            st.session_state.weather_lon  = loc.get("lon", 78.46)
            st.session_state.weather_city = f"{loc.get('city','')}, {loc.get('country','')}".strip(", ")

    lat  = st.session_state.weather_lat
    lon  = st.session_state.weather_lon
    city = st.session_state.weather_city

    with st.spinner("🌤️ Fetching weather data..."):
        weather = get_weather(lat, lon)

    if "error" in weather or not weather:
        st.error("Could not fetch weather data. Please check your internet connection.")
        return

    current = weather.get("current", {})
    temp     = current.get("temperature_2m", 25)
    humidity = current.get("relative_humidity_2m", 60)
    uv       = current.get("uv_index", 3)
    precip   = current.get("precipitation", 0)
    wcode    = current.get("weather_code", 1)
    wind     = current.get("wind_speed_10m", 10)

    wdesc, wicon = WMO_CODES.get(wcode, ("Unknown", "🌤️"))

    # ── Weather banner ────────────────────────────────────────────────────
    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#FAE8ED,#EDE8FA);border-radius:24px;
         padding:2rem;margin-bottom:1.5rem;box-shadow:0 4px 20px rgba(196,97,122,0.1)'>
      <div style='display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1rem'>
        <div>
          <div style='font-size:0.75rem;text-transform:uppercase;letter-spacing:2px;color:#A0788A;margin-bottom:0.3rem'>
            📍 {city}
          </div>
          <div style='font-family:Cormorant Garamond,serif;font-size:1.8rem;font-weight:300;color:#2C1A24'>
            {wicon} {wdesc}
          </div>
          <div style='font-size:0.82rem;color:#6B4A58;margin-top:0.3rem'>
            Updated {datetime.now().strftime("%I:%M %p")}
          </div>
        </div>
        <div style='display:flex;gap:1.5rem;flex-wrap:wrap'>
          <div style='text-align:center'>
            <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>TEMP</div>
            <div style='font-family:Cormorant Garamond,serif;font-size:2.2rem;font-weight:300;color:#2C1A24'>{temp:.0f}°</div>
          </div>
          <div style='text-align:center'>
            <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>HUMIDITY</div>
            <div style='font-family:Cormorant Garamond,serif;font-size:2.2rem;font-weight:300;color:#2C1A24'>{humidity:.0f}%</div>
          </div>
          <div style='text-align:center'>
            <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>UV INDEX</div>
            <div style='font-family:Cormorant Garamond,serif;font-size:2.2rem;font-weight:300;
                 color:{"#8B2020" if uv>=8 else "#C4956A" if uv>=6 else "#7A5C20" if uv>=3 else "#2D5A28"}'>{uv:.0f}</div>
          </div>
          <div style='text-align:center'>
            <div style='font-size:0.65rem;text-transform:uppercase;letter-spacing:1px;color:#A0788A'>WIND</div>
            <div style='font-family:Cormorant Garamond,serif;font-size:2.2rem;font-weight:300;color:#2C1A24'>{wind:.0f}</div>
            <div style='font-size:0.6rem;color:#A0788A'>km/h</div>
          </div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Skin tips ─────────────────────────────────────────────────────────
    st.markdown("<div class='section-title'>Today's Skin Advice</div>", unsafe_allow_html=True)

    tips = _skin_tips_from_weather(temp, humidity, uv, wcode)

    level_colors = {
        "Extreme": ("#FAD5D5", "#8B2020", "#C4617A"),
        "High":    ("#FBF0D9", "#7A5C20", "#F0C98A"),
        "Moderate":("#FBF0D9", "#7A5C20", "#F0C98A"),
        "Very Dry Air": ("#FAD5D5", "#8B2020", "#E8849A"),
        "Dry Air": ("#FBF0D9", "#7A5C20", "#F0C98A"),
        "Very Humid": ("#EDE8FA", "#4A3A7A", "#C4B5E8"),
        "Humid": ("#EDE8FA", "#4A3A7A", "#C4B5E8"),
        "Ideal": ("#D4EAD0", "#2D5A28", "#A8C5A0"),
        "Very Cold": ("#EDE8FA", "#4A3A7A", "#C4B5E8"),
        "Cold": ("#EDE8FA", "#4A3A7A", "#C4B5E8"),
        "Very Hot": ("#FAD5D5", "#8B2020", "#E8849A"),
        "Warm": ("#FBF0D9", "#7A5C20", "#F0C98A"),
        "Rainy": ("#EDE8FA", "#4A3A7A", "#C4B5E8"),
        "Low": ("#D4EAD0", "#2D5A28", "#A8C5A0"),
    }

    for tip in tips:
        level = tip["level"]
        bg, tc, border = level_colors.get(level, ("#FAE8ED", "#C4617A", "#E8849A"))
        st.markdown(f"""
        <div style='background:{bg};border-left:4px solid {border};border-radius:16px;
             padding:1.2rem 1.5rem;margin:0.6rem 0'>
          <div style='display:flex;align-items:center;gap:0.8rem;margin-bottom:0.4rem'>
            <span style='font-size:1.3rem'>{tip["icon"]}</span>
            <span style='font-weight:600;color:{tc};font-size:0.88rem'>{tip["category"]}</span>
            <span style='background:white;color:{tc};padding:0.15rem 0.6rem;
                 border-radius:999px;font-size:0.72rem;font-weight:600;opacity:0.8'>{level}</span>
          </div>
          <div style='color:{tc};font-size:0.9rem;line-height:1.6'>{tip["tip"]}</div>
        </div>""", unsafe_allow_html=True)

    # ── Quick skin alert card ─────────────────────────────────────────────
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    overall = "Great day for skincare" if humidity >= 40 and uv < 6 and temp > 10 and temp < 30 else \
              "High UV — protect your skin" if uv >= 6 else \
              "Dry conditions — hydrate well" if humidity < 40 else \
              "Extreme heat — go lightweight"

    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#F2B5C0,#C4617A);border-radius:20px;
         padding:1.5rem 2rem;text-align:center;color:white'>
      <div style='font-size:0.75rem;text-transform:uppercase;letter-spacing:2px;opacity:0.8;margin-bottom:0.3rem'>
        Today's Skin Verdict
      </div>
      <div style='font-family:Cormorant Garamond,serif;font-size:1.8rem;font-weight:300'>
        {overall}
      </div>
    </div>""", unsafe_allow_html=True)
