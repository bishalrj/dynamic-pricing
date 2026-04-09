import streamlit as st
import requests
import pandas as pd
import time
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
import os
import random

st.set_page_config(page_title="Dynamic Pricing MLOps", layout="wide", page_icon="🚕")

API_URL = "http://localhost:8000/predict_price"

# -----------------
# UTILS & DATA
# -----------------
BANGALORE_ZONES = {
    "Electronic City": {"lat": 12.8399, "lon": 77.6770},
    "Whitefield": {"lat": 12.9698, "lon": 77.7499},
    "Indiranagar": {"lat": 12.9716, "lon": 77.6411},
    "Sarjapur": {"lat": 12.9226, "lon": 77.6823}
}

def load_feedback_data():
    if os.path.exists("output/realtime_feedback.csv"):
        return pd.read_csv("output/realtime_feedback.csv")
    return pd.DataFrame()

# -----------------
# UI COMPONENTS
# -----------------
st.sidebar.title(" MLOps Navigation")
app_mode = st.sidebar.radio("Go to", ["Live Pricing Engine", "A/B Testing Dashboard", "MLOps Health Monitor"])

if app_mode == "Live Pricing Engine":
    st.title(" Real-Time Pricing Engine")
    st.markdown("Simulate a live ride request and fetch real-time dynamic pricing from the FastAPI Model.")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Manual Request & Live Stream")
        zone = st.selectbox("Pickup Location (Zone)", list(BANGALORE_ZONES.keys()))
        weather = st.selectbox("Weather", ["clear", "cloudy", "rain"])
        traffic = st.selectbox("Traffic Condition", ["low", "medium", "high"])
        
        if st.button("Predict Single Surge", use_container_width=True):
            with st.spinner("Calling ML API..."):
                payload = {
                    "timestamp": datetime.now().isoformat(),
                    "zone": zone,
                    "weather": weather,
                    "traffic": traffic
                }
                try:
                    response = requests.post(API_URL, json=payload)
                    if response.status_code == 200:
                        res_data = response.json()
                        st.success("API Call Successful!")
                        
                        c1, c2 = st.columns(2)
                        c1.metric("Predicted Demand", round(res_data['predicted_demand'], 2))
                        c2.metric("Driver Supply", round(res_data['predicted_supply'], 2))
                        
                        surge = res_data['surge_multiplier']
                        st.markdown(f"###  Surge Multiplier: **{round(surge, 2)}x**")
                    else:
                        st.error(f"API Error: {response.text}")
                except Exception as e:
                    st.error(f"Connection failed! Is FastAPI running? {e}")

        st.divider()
        if st.button(" Start Real-Time Traffic Stream", type="primary", use_container_width=True):
            st.write(" Streaming active...")
            chart_placeholder = st.empty()
            metric_placeholder = st.empty()
            
            stream_data = pd.DataFrame(columns=["time", "surge"])
            
            for i in range(15): # Run stream for 15 data points
                t = datetime.now()
                traffic_sim = random.choice(["low", "medium", "high"])
                weather_sim = random.choice(["clear", "rain", "cloudy"])
                
                payload = {"timestamp": t.isoformat(), "zone": zone, "weather": weather_sim, "traffic": traffic_sim}
                
                try:
                    res = requests.post(API_URL, json=payload)
                    surge = res.json()["surge_multiplier"]
                except:
                    surge = 1.0
                    
                new_row = {"time": t.strftime("%H:%M:%S"), "surge": surge}
                stream_data = pd.concat([stream_data, pd.DataFrame([new_row])], ignore_index=True)
                
                with chart_placeholder.container():
                    fig = px.line(stream_data, x="time", y="surge", title=f"Live Surge Stream ({zone})", template="plotly_dark", markers=True)
                    fig.update_layout(yaxis_range=[0.5, 3.5])
                    st.plotly_chart(fig, use_container_width=True)
                    
                delta_val = surge - stream_data['surge'].iloc[-2] if len(stream_data) > 1 else 0
                metric_placeholder.metric("Real-Time Surge", f"{surge:.2f}x", delta=f"{delta_val:.2f}")
                time.sleep(1.5)
                    
    with col2:
        st.subheader("Bangalore Spatial Demand")
        map_data = pd.DataFrame([
            {"Zone": z, "lat": loc["lat"], "lon": loc["lon"], "Demand Size": 10 + (30 if z == zone else 0)} 
            for z, loc in BANGALORE_ZONES.items()
        ])
        
        fig = px.scatter_mapbox(
            map_data, lat="lat", lon="lon", hover_name="Zone", 
            size="Demand Size", color_discrete_sequence=["#00ffcc"],
            zoom=10.5, height=600, mapbox_style="carto-darkmatter",
            title="Active Operational Zones"
        )
        st.plotly_chart(fig, use_container_width=True)

elif app_mode == "A/B Testing Dashboard":
    st.title(" A/B Testing Results: Static vs Dynamic")
    st.markdown("Evaluating the business impact of the Dynamic Pricing ML Model on conversion and revenue using simulated historical logs.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Trip Conversion Rate")
        st.markdown("Percentage of users booking a ride after seeing the price.")
        fig_conv = go.Figure(data=[
            go.Bar(name='Group A (Static)', x=['Conversion'], y=[59.32], marker_color='#E53935'),
            go.Bar(name='Group B (Dynamic)', x=['Conversion'], y=[45.10], marker_color='#43A047')
        ])
        fig_conv.update_layout(barmode='group', template='plotly_dark', height=400)
        st.plotly_chart(fig_conv, use_container_width=True)
        st.info("P-value: 1.21e-168. **Group A (Static) maintains a higher raw conversion volume.**")
        
    with col2:
        st.subheader("Average Revenue Per User ($)")
        st.markdown("Gross income successfully collected per dispatched ride.")
        fig_rev = go.Figure(data=[
            go.Bar(name='Group A (Static)', x=['Revenue'], y=[6.75], marker_color='#E53935'),
            go.Bar(name='Group B (Dynamic)', x=['Revenue'], y=[8.55], marker_color='#43A047') 
        ])
        fig_rev.update_layout(barmode='group', template='plotly_dark', height=400)
        st.plotly_chart(fig_rev, use_container_width=True)
        st.success("P-value: 8.77e-21. **Group B (Dynamic Pricing) mathematically optimizes gross revenue.**")

elif app_mode == "MLOps Health Monitor":
    st.title(" MLOps System Health")
    st.markdown("Monitoring data distribution shifts and ML API telemetry in real-time.")
    
    df = load_feedback_data()
    
    if df.empty:
        st.warning("No real-time feedback data available yet. Stream some traffic on the Live Pricing Engine!")
    else:
        st.subheader(f"Data Drift Monitor (N = {len(df)} recent predictions)")
        
        drift_image_path = "output/reports/drift_KDE_report.png"
        if os.path.exists(drift_image_path):
            st.image(drift_image_path, caption="Orchestrator SciPy Kolmogorov-Smirnov Validation", use_container_width=True)
            st.success("The Reliability Orchestrator is actively running KS-tests in the background and capturing these continuous distributions.")
        else:
            st.info("Drift report not yet generated by the background Orchestrator. Waiting for volume threshold...")

        st.divider()
        st.subheader("Real-Time Prediction Telemetry")
        
        df['datetime'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values("datetime")
        
        fig = px.line(df, x='datetime', y=['demand_pred', 'supply_pred'], 
                      labels={'value': 'Model Forecasts', 'datetime': 'Timestamp'}, 
                      title="Demand vs Driver Supply Telemetry", template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)
