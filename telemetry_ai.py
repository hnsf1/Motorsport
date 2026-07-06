import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(layout="wide")
st.title("Motorsport Strategy Engine")

st.sidebar.header("Driver A")
laps_a_input = st.sidebar.text_input("Driver A Lap Times", "92.1,92.2,92.4,92.7,93.0")
compound_a = st.sidebar.selectbox("Driver A Compound", ["Soft", "Medium", "Hard"])
st.sidebar.divider()
st.sidebar.header("Driver B")
laps_b_input = st.sidebar.text_input("Driver B Lap Times", "92.4,92.5,92.6,92.8,93.1")
compound_b = st.sidebar.selectbox("Driver Compound", ["Soft", "Medium", "Hard"])
st.sidebar.divider()
fuel_load = st.sidebar.slider("Fuel Load (kg)", 0,110,50)
track_temp = st.sidebar.slider("Track Temperature (C)", 10,50,30)

laps_a = [float(x.strip()) for x in laps_a_input.split(",")]
laps_b = [float(x.strip()) for x in laps_b_input.split(",")]
x_a = np.arange(len(laps_a))
x_b = np.arange(len(laps_b))
coeffs_a = np.polyfit(x_a, laps_a, 2)
coeffs_b = np.polyfit(x_b, laps_b, 2)
future_laps = np.arange(20)
curve_a = np.polyval(coeffs_a, future_laps)
curve_b = np.polyval(coeffs_b, future_laps)

compound_deg = {"Soft": 1.25, "Medium": 1.0, "Hard": 0.8}
curve_a *= compound_deg[compound_a]
curve_b *= compound_deg[compound_b]

fuel_effect = fuel_load * 0.03
temp_effect = (track_temp - 30) * 0.015
curve_a += fuel_effect + temp_effect
curve_b += fuel_effect + temp_effect

delta = curve_b - curve_a
avg_delta = np.mean(delta)

gradient_a = np.gradient(curve_a)
gradient_b = np.gradient(curve_b)
pit_a = None
pit_b = None
for i, value in enumerate(gradient_a):
    if value > 0.18:
        pit_a = i
        break
for i, value in enumerate(gradient_b):
    if value > 0.18:
|        pit_b = i
        break

strategy_message = ""
if avg_delta < -0.2:
    strategy_message = "Driver A currently has a stronger long-run pace"
elif avg_delta > 0.2:
    strategy_message = "Driver B currently has a stronger long-run pace"
else:
    strategy_message = "Both drivers have similar projected pace"

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Average Delta", f"{round(avg_delta, 3)} s")
with col2:
    st.metric("Driver A Pit Window", f"Lap {pit_a}" if pit_a else "Stable")
with col3:
    st.metric("Driver B Pit Window", f"Lap {pit_a}" if pit_a else "Stable")

fig = go.Figure()
fig.add_trace(go.Scatter(x=future_laps, y=curve_a, mode="lines", name="Driver A"))
fig.add_trace(go.Scatter(x=future_laps, y=curve_b, mode="lines", name="Driver B"))
fig.update_layout(title="Projected Stint Comparison", xaxis_title="Lap", yaxis_title="Lap Time (s)", height=650)
st.plotly_chart(fig, use_container_width=True)

delta_fig = go.Figure()
delta_fig.add_trace(go.Scatter(x=future_laps, y=delta, mode="lines", name="Delta"))
delta_fig.update_layout(title="Pace Delta", xaxis_title="Lap", yaxis_title="Delta (s)", height=400)
st.plotly_chart(delta_fig, use_container_width=True)

st.subheader("Strategy Insight")
st.info(strategy_message)
if pit_a:
    st.warning(f"Driver A degradation spike predicted around lap {pit_a}")
if pit_b:
    st.warning(f"Driver B degradation spike predicted around lap {pit_b}")
if compound_a == "Soft" and compound_b == "Hard":
    st.info("Potential undercut advantage for Driver A")
if compound_b == "Soft" and compound_b == "Hard":
    st.info("Potential undercut advantage for Driver B")
