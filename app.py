import streamlit as st
import requests
from geopy.geocoders import Nominatim
import pandas as pd
from datetime import datetime

# Page Configuration
st.set_page_config(
    page_title="🌤️ Real-Time Weather App", 
    page_icon="🌦️", 
    layout="wide"
)

st.title("🌍 Real-Time World Weather App")
st.markdown("### Get **Current Weather + 7-Day Forecast** for any city in the world!")

# Sidebar
st.sidebar.header("Options")
unit = st.sidebar.radio("Temperature Unit", ["Celsius (°C)", "Fahrenheit (°F)"], horizontal=True)
show_chart = st.sidebar.checkbox("Show Temperature Chart", value=True)

# Main Input
city_input = st.text_input(
    "Enter City Name", 
    placeholder="Chennai, Tamil Nadu or New York, USA",
    help="For better results, add state/country (e.g., 'Mumbai, India')"
)

if st.button("🌡️ Get Weather", type="primary", use_container_width=True):
    if not city_input.strip():
        st.error("Please enter a city name!")
    else:
        with st.spinner(f"Fetching latest weather for {city_input}..."):
            try:
                # Get coordinates
                geolocator = Nominatim(user_agent="weather_app_sesai")
                location = geolocator.geocode(city_input.strip(), timeout=10)
                
                if location is None:
                    st.error("❌ Location not found! Try with country (e.g., 'Chennai, India')")
                else:
                    lat, lon = location.latitude, location.longitude
                    
                    # Enhanced API call - Current + Daily 7-day forecast
                    url = (
                        f"https://api.open-meteo.com/v1/forecast?"
                        f"latitude={lat}&longitude={lon}"
                        f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
                        f"precipitation,weather_code,wind_speed_10m,wind_direction_10m"
                        f"&daily=weather_code,temperature_2m_max,temperature_2m_min,"
                        f"precipitation_sum,wind_speed_10m_max"
                        f"&timezone=auto"
                    )
                    
                    response = requests.get(url, timeout=15)
                    response.raise_for_status()
                    data = response.json()
                    
                    current = data['current']
                    daily = data['daily']
                    
                    # Weather code mapping with beautiful emojis
                    weather_codes = {
                        0: "☀️ Clear sky", 1: "🌤️ Mainly clear", 2: "⛅ Partly cloudy", 
                        3: "☁️ Overcast", 45: "🌫️ Fog", 48: "🌫️ Fog",
                        51: "🌦️ Light drizzle", 53: "🌦️ Drizzle", 55: "🌧️ Dense drizzle",
                        61: "🌧️ Slight rain", 63: "🌧️ Moderate rain", 65: "🌧️ Heavy rain",
                        71: "❄️ Slight snow", 73: "❄️ Moderate snow", 75: "❄️ Heavy snow",
                        80: "🌦️ Rain showers", 81: "🌧️ Rain showers", 82: "⛈️ Violent showers",
                        95: "⛈️ Thunderstorm", 96: "⛈️ Thunderstorm + hail", 99: "⛈️ Heavy thunderstorm"
                    }
                    
                    current_desc = weather_codes.get(current['weather_code'], "🌥️ Unknown")
                    
                    # Unit conversion if Fahrenheit selected
                    temp_unit = "°C" if unit == "Celsius (°C)" else "°F"
                    def to_f(c): return round((c * 9/5) + 32, 1)
                    
                    curr_temp = current['temperature_2m'] if unit == "Celsius (°C)" else to_f(current['temperature_2m'])
                    feels_like = current['apparent_temperature'] if unit == "Celsius (°C)" else to_f(current['apparent_temperature'])
                    
                    # ===================== CURRENT WEATHER =====================
                    st.success(f"**{location.address}**")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Temperature", f"{curr_temp} {temp_unit}")
                    with col2:
                        st.metric("Feels Like", f"{feels_like} {temp_unit}")
                    with col3:
                        st.metric("Humidity", f"{current['relative_humidity_2m']}%")
                    with col4:
                        st.metric("Precipitation", f"{current['precipitation']} mm")
                    
                    st.markdown(f"### **Condition:** {current_desc}")
                    
                    c1, c2 = st.columns(2)
                    with c1:
                        st.info(f"**Wind Speed** : {current['wind_speed_10m']} km/h")
                    with c2:
                        st.info(f"**Wind Direction** : {current['wind_direction_10m']}°")
                    
                    st.caption(f"Updated: {current['time']}")
                    
                    # ===================== 7-DAY FORECAST =====================
                    st.markdown("---")
                    st.subheader("📅 7-Day Forecast")
                    
                    forecast_data = []
                    for i in range(7):
                        day = daily['time'][i]
                        max_t = daily['temperature_2m_max'][i]
                        min_t = daily['temperature_2m_min'][i]
                        precip = daily['precipitation_sum'][i]
                        desc = weather_codes.get(daily['weather_code'][i], "🌥️")
                        
                        if unit == "Fahrenheit (°F)":
                            max_t = to_f(max_t)
                            min_t = to_f(min_t)
                        
                        forecast_data.append({
                            "Date": day,
                            "Condition": desc,
                            "Max Temp": f"{max_t} {temp_unit}",
                            "Min Temp": f"{min_t} {temp_unit}",
                            "Precip (mm)": precip
                        })
                    
                    df_forecast = pd.DataFrame(forecast_data)
                    st.dataframe(df_forecast, use_container_width=True, hide_index=True)
                    
                    # ===================== TEMPERATURE CHART =====================
                    if show_chart:
                        st.markdown("---")
                        st.subheader("📈 Temperature Trend (7 Days)")
                        
                        chart_df = pd.DataFrame({
                            "Date": daily['time'],
                            "Max Temperature": [to_f(t) if unit == "Fahrenheit (°F)" else t for t in daily['temperature_2m_max']],
                            "Min Temperature": [to_f(t) if unit == "Fahrenheit (°F)" else t for t in daily['temperature_2m_min']]
                        })
                        
                        st.line_chart(
                            chart_df.set_index("Date"), 
                            y=["Max Temperature", "Min Temperature"],
                            color=["#ff4b4b", "#4b9eff"]
                        )
                    
            except Exception as e:
                st.error(f"⚠️ Something went wrong: {e}")
                st.info("Tip: Try a more specific location like 'Chennai, Tamil Nadu, India'")

# Footer
st.markdown("---")
st.caption("Supports **every country & state** • 7-Day Forecast • Interactive Chart")