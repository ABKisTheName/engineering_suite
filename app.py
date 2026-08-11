import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from engineering import Fluid, Pipe, ThermalSystem

st.set_page_config(page_title="Engineering Suite", layout="wide", page_icon="⚙️")

# Sidebar Navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Select Module:", [
    "Module A: Pipe Flow Analyser", 
    "Module B: Heat Transfer Calculator", 
    "Module C: Rock & Fluid Data Dashboard"
])

# ==========================================
# MODULE A: PIPE FLOW ANALYSER
# ==========================================
if page == "Module A: Pipe Flow Analyser":
    st.title("🌊 Pipe Flow Analyser")
    st.markdown("Analyze hydraulics, Reynolds numbers, and pressure drops across dynamic flow rates.")
    
    col_in, col_out = st.columns([1, 2])
    
    with col_in:
        st.subheader("1. Fluid Properties")
        fluid_choice = st.selectbox("Select Fluid Preset", list(Fluid.PRESETS.keys()) + ["Custom"])
        
        if fluid_choice != "Custom":
            rho = Fluid.PRESETS[fluid_choice]["density"]
            mu = Fluid.PRESETS[fluid_choice]["viscosity"]
            st.info(f"Density: {rho} kg/m³ | Viscosity: {mu} Pa·s")
        else:
            rho = st.number_input("Density (kg/m³)", value=1000.0, min_value=0.1)
            mu = st.number_input("Dynamic Viscosity (Pa·s)", value=0.001, format="%.6f", min_value=1e-7)
            
        fluid = Fluid(fluid_choice, rho, mu)
        
        st.subheader("2. Pipe Geometry")
        d_mm = st.number_input("Inner Diameter (mm)", value=50.0, min_value=1.0)
        length = st.number_input("Pipe Length (m)", value=100.0, min_value=0.1)
        roughness_mm = st.number_input("Pipe Roughness (mm)", value=0.045, format="%.4f", min_value=0.0)
        
        st.subheader("3. Operating Flow")
        flow_lpm = st.number_input("Flow Rate (L/min)", value=150.0, min_value=0.1)

    # Conversion & Processing
    pipe = Pipe(diameter=d_mm/1000.0, length=length, roughness=roughness_mm/1000.0)
    q_m3s = flow_lpm / (60.0 * 1000.0)
    
    try:
        results = pipe.calculate_flow(fluid, q_m3s)
        
        with col_out:
            st.subheader("Results")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Velocity", f"{results['velocity']:.2f} m/s")
            m2.metric("Reynolds No.", f"{results['reynolds']:.0f}")
            m3.metric("Friction Factor", f"{results['friction_factor']:.4f}")
            m4.metric("Pressure Drop", f"{results['delta_p_kPa']:.2f} kPa")
            
            # Interactive Curve: ΔP vs Flow Rate
            q_range_lpm = np.linspace(10, flow_lpm * 2, 50)
            dp_list = []
            for q_val in q_range_lpm:
                res = pipe.calculate_flow(fluid, q_val / (60.0 * 1000.0))
                dp_list.append(res['delta_p_kPa'])
                
            fig = px.line(x=q_range_lpm, y=dp_list, labels={'x': 'Flow Rate (L/min)', 'y': 'Pressure Drop (kPa)'},
                          title="System Curve: Pressure Drop vs. Flow Rate")
            fig.add_scatter(x=[flow_lpm], y=[results['delta_p_kPa']], mode='markers', name='Operating Point', marker=dict(size=12, color='red'))
            st.plotly_chart(fig, use_container_width=True)
            
            # Export CSV
            export_df = pd.DataFrame({"FlowRate_Lpm": q_range_lpm, "PressureDrop_kPa": dp_list})
            st.download_button("📥 Export Curve Data to CSV", export_df.to_csv(index=False), "pipe_flow_results.csv", "text/csv")
            
    except Exception as e:
        st.error(f"Calculation Error: {e}")

# ==========================================
# MODULE B: HEAT TRANSFER CALCULATOR
# ==========================================
elif page == "Module B: Heat Transfer Calculator":
    st.title("🔥 Heat Transfer Calculator")
    
    tab1, tab2 = st.tabs(["1D Conduction (Fourier)", "Dynamic Cooling (Newton)"])
    
    with tab1:
        st.subheader("Steady-State Conduction Across Flat Surface")
        c1, c2 = st.columns(2)
        with c1:
            k = st.number_input("Thermal Conductivity k (W/m·K)", value=50.0, help="Higher values conduct heat faster (e.g., metals).")
            area = st.number_input("Surface Area A (m²)", value=2.0)
            thick = st.number_input("Wall Thickness L (m)", value=0.05)
        with c2:
            t_in = st.number_input("Inside Temp T1 (°C)", value=100.0)
            t_out = st.number_input("Outside Temp T2 (°C)", value=25.0)
            
            q_watts = ThermalSystem.steady_state_conduction(k, area, thick, t_in, t_out)
            st.metric("Total Heat Transfer Rate (Q)", f"{q_watts/1000.0:.2f} kW")

    with tab2:
        st.subheader("Transient Newton's Law of Cooling")
        sc1, sc2 = st.columns([1, 2])
        
        with sc1:
            t0 = st.slider("Initial Temp T₀ (°C)", 50.0, 300.0, 150.0)
            t_inf = st.slider("Ambient Temp T<sub>∞</sub> (°C)", -10.0, 50.0, 25.0)
            k_cool = st.slider("Cooling Rate Coeff k (1/s)", 0.001, 0.05, 0.01, step=0.001)
            t_max = st.slider("Max Time Horizon (seconds)", 60, 1200, 300)
            
        with sc2:
            time_pts, temp_pts = ThermalSystem.newton_cooling_curve(t0, t_inf, k_cool, t_max)
            
            fig = px.line(x=time_pts, y=temp_pts, labels={'x': 'Time (s)', 'y': 'Temperature (°C)'},
                          title="Transient Temperature Response")
            fig.add_hline(y=t_inf, line_dash="dash", line_color="green", annotation_text="Ambient Threshold")
            st.plotly_chart(fig, use_container_width=True)

# ==========================================
# MODULE C: ROCK & FLUID DATA DASHBOARD
# ==========================================
elif page == "Module C: Rock & Fluid Data Dashboard":
    st.title("🪨 Rock & Fluid Data Dashboard")
    
    uploaded_file = st.file_uploader("Upload CSV Dataset (e.g., Porosity/Permeability log)", type=["csv"])
    
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        
        st.subheader("Raw Data Summary")
        st.dataframe(df.head(5))
        st.write(df.describe())
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(numeric_cols) >= 2:
            st.subheader("Filtering & Visualization")
            filter_col = st.selectbox("Select Filter Column", numeric_cols)
            min_val, max_val = float(df[filter_col].min()), float(df[filter_col].max())
            
            selected_cutoff = st.slider(f"Show rows where {filter_col} ≥", min_val, max_val, min_val)
            filtered_df = df[df[filter_col] >= selected_cutoff]
            
            st.write(f"Showing {len(filtered_df)} of {len(df)} records.")
            
            # Visualizations
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                hist_col = st.selectbox("Histogram Property", numeric_cols, index=0)
                fig_hist = px.histogram(filtered_df, x=hist_col, title=f"Distribution of {hist_col}")
                st.plotly_chart(fig_hist, use_container_width=True)
                
            with col_chart2:
                x_axis = st.selectbox("Crossplot X-Axis", numeric_cols, index=0)
                y_axis = st.selectbox("Crossplot Y-Axis", numeric_cols, index=min(1, len(numeric_cols)-1))
                fig_scatter = px.scatter(filtered_df, x=x_axis, y=y_axis, title=f"{y_axis} vs {x_axis}")
                st.plotly_chart(fig_scatter, use_container_width=True)

            # Download filtered data
            st.download_button("📥 Download Filtered Data as CSV", filtered_df.to_csv(index=False), "filtered_rock_data.csv", "text/csv")
        else:
            st.warning("Please upload a CSV containing at least two numerical columns.")
    else:
        st.info("💡 Upload a CSV file to get started. Don't have one? Generate a test CSV with columns Porosity, Permeability, and Water_Sat!")