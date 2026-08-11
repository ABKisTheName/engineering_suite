"""
Multi-Module Engineering Suite Dashboard
Author: Engineering Suite Project
Description: Professional Streamlit Web Application for Hydraulics, 
             Heat Transfer, and Petrophysical Reservoir Analytics.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Import core classes from engineering module
from engineering import Fluid, Pipe, ThermalSystem

# ==============================================================================
# 1. PAGE CONFIGURATION & CUSTOM STYLING
# ==============================================================================
st.set_page_config(
    page_title="Engineering Suite Pro",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for custom UI cards, metrics, and sleek headers
st.markdown("""
    <style>
    /* Metric Card Custom Styling */
    div[data-testid="stMetric"] {
        background-color: #1e222d;
        border: 1px solid #2e364f;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    div[data-testid="stMetric"] label {
        font-size: 0.9rem !important;
        font-weight: 600 !important;
        color: #8a99ad !important;
    }
    /* Primary Action Buttons */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: bold;
        background-color: #0066cc;
        color: white;
        border: none;
        padding: 10px 16px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #0052a3;
        box-shadow: 0 4px 12px rgba(0, 102, 204, 0.4);
    }
    </style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. SIDEBAR NAVIGATION
# ==============================================================================
st.sidebar.title("⚙️ Engineering Suite")
st.sidebar.caption("Interactive Computation & Visualization Engine")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Select Module",
    [
        "Module A: Pipe Flow Analyser", 
        "Module B: Heat Transfer Calculator", 
        "Module C: Rock & Fluid Data Dashboard"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info("💡 Pro Tip: Toggle input parameters in real-time to observe dynamic updates on system performance curves.")

# ==============================================================================
# MODULE A: PIPE FLOW ANALYSER
# ==============================================================================
if page == "Module A: Pipe Flow Analyser":
    st.title("🌊 Module A: Pipe Flow & Hydraulics Analyser")
    st.markdown("Model fluid hydraulics, determine flow regimes (*Laminar vs. Turbulent*), and compute pressure drops using the Darcy-Weisbach and Swamee-Jain equations.")
    st.markdown("---")

    col_fluid, col_pipe = st.columns(2, gap="large")

    # --- Fluid Configuration ---
    with col_fluid:
        st.subheader("1. Fluid Selection & Properties")
        preset_choice = st.selectbox(
            "Fluid Medium Preset", 
            list(Fluid.PRESETS.keys()) + ["Custom Fluid Specification"],
            help="Select a standard fluid preset or build a custom fluid medium."
        )

        if preset_choice == "Custom Fluid Specification":
            c_f1, c_f2 = st.columns(2)
            with c_f1:
                rho = st.number_input("Density ρ (kg/m³)", value=1000.0, min_value=0.1, step=10.0)
            with c_f2:
                mu = st.number_input("Viscosity μ (Pa·s)", value=0.001000, format="%.6f", min_value=0.000001, step=0.0001)
            fluid_obj = Fluid("Custom Fluid", rho, mu)
        else:
            fluid_obj = Fluid.from_preset(preset_choice)
            st.success(f"Selected Preset: {fluid_obj.name}\n\n* Density (ρ): {fluid_obj.density:,.1f} kg/m³\n* Dynamic Viscosity (μ): {fluid_obj.viscosity:.6f} Pa·s")

    # --- Pipe Geometry & Flow Configuration ---
    with col_pipe:
        st.subheader("2. Pipe Geometry & Operating Parameters")
        c_p1, c_p2 = st.columns(2)
        with c_p1:
            diameter_mm = st.number_input("Inner Diameter (mm)", value=50.0, min_value=1.0, step=5.0, help="Inside pipe diameter in millimeters.")
            length_m = st.number_input("Pipe Length (m)", value=100.0, min_value=0.1, step=10.0, help="Total pipeline distance in meters.")
        with c_p2:
            roughness_mm = st.number_input("Roughness ε (mm)", value=0.045, format="%.4f", min_value=0.0, help="Commercial steel ≈ 0.045 mm")
            flow_rate_lpm = st.number_input("Volumetric Flow (L/min)", value=150.0, min_value=0.1, step=10.0)

    # Conversions to SI units
    diameter_m = diameter_mm / 1000.0
    roughness_m = roughness_mm / 1000.0
    flow_rate_m3s = flow_rate_lpm / 60000.0

    st.markdown("---")

    # --- Calculations & Execution ---
    try:
        pipe_obj = Pipe(diameter=diameter_m, length=length_m, roughness=roughness_m)
        res = pipe_obj.calculate_flow(fluid_obj, flow_rate_m3s)

        st.subheader("⚡ Instant Hydraulic Performance Metrics")
        
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Flow Velocity", f"{res['velocity']:.2f} m/s", help="Average fluid velocity in pipe cross-section")
        m2.metric("Reynolds Number (Re)", f"{res['reynolds']:,.0f}", help="Laminar < 2300 | Turbulent > 2300")
        
        # Color coding flow regime
        regime_badge = "🔴 Turbulent" if res["regime"] == "Turbulent" else "🔵 Laminar"
        m3.metric("Flow Regime", regime_badge, f"f = {res['friction_factor']:.4f}")
        
        m4.metric("Total Pressure Drop", f"{res['pressure_drop_bar']:.3f} bar", f"{res['pressure_drop_pa']:,.0f} Pa")

        # --- Interactive Visual Analytics ---
        st.markdown("---")
        st.subheader("📈 Interactive System Curve (ΔP vs. Flow Rate)")
        
        # Dynamic Curve Data Generation
        q_range_lpm = np.linspace(max(5.0, flow_rate_lpm * 0.1), flow_rate_lpm * 2.2, 60)
        dp_bars = [pipe_obj.calculate_flow(fluid_obj, q / 60000.0)["pressure_drop_bar"] for q in q_range_lpm]
        
        df_curve = pd.DataFrame({"Flow Rate (L/min)": q_range_lpm, "Pressure Drop (bar)": dp_bars})

        # Plotly Graph Construction
        fig_pipe = go.Figure()
        fig_pipe.add_trace(go.Scatter(
            x=df_curve["Flow Rate (L/min)"], 
            y=df_curve["Pressure Drop (bar)"],
            mode="lines",
            name="System Curve",
            line=dict(color="#0066cc", width=3)
        ))
        fig_pipe.add_trace(go.Scatter(
            x=[flow_rate_lpm], 
            y=[res["pressure_drop_bar"]],
            mode="markers+text",
            name="Operating Point",
            text=[f"  {res['pressure_drop_bar']:.2f} bar @ {flow_rate_lpm:.0f} L/min"],
            textposition="top left",
            marker=dict(color="#ff3333", size=14, symbol="diamond")
        ))
        
        fig_pipe.update_layout(
            template="plotly_dark",
            margin=dict(l=40, r=40, t=40, b=40),
            xaxis_title="Volumetric Flow Rate (L/min)",
            yaxis_title="Pressure Loss ΔP (bar)",
            hovermode="x unified"
        )
        st.plotly_chart(fig_pipe, use_container_width=True)

        # Export Button
        st.download_button(
            label="📥 Download System Curve Data (CSV)",
            data=df_curve.to_csv(index=False),
            file_name="pipe_system_curve.csv",
            mime="text/csv"
        )

    except Exception as err:
        st.error(f"❌ Calculation Boundary Error: {err}")

# ==============================================================================
# MODULE B: HEAT TRANSFER CALCULATOR
# ==============================================================================     
elif page == "Module B: Heat Transfer Calculator":
    st.title("🔥 Module B: Heat Transfer & Thermal Analytics")
    st.markdown("Evaluate conduction thermal losses and dynamic body cooling regimes.")
    st.markdown("---")

    tab_conduction, tab_cooling = st.tabs(["🔥 1D Steady-State Conduction", "❄️ Transient Newton Cooling"])

    # --- TAB 1: CONDUCTION ---
    with tab_conduction:
        st.subheader("Fourier's Law Conduction Analysis")
        st.caption("Solves Q = k · A · (T_hot - T_cold) / L")

        col_c1, col_c2 = st.columns(2, gap="large")
        with col_c1:
            k_val = st.number_input("Thermal Conductivity k (W/m·K)", value=45.0, min_value=0.01, help="Carbon Steel ≈ 45, Copper ≈ 385, Insulation ≈ 0.04")
            area_val = st.number_input("Cross-Sectional Area A (m²)", value=2.0, min_value=0.01)
            thick_val = st.number_input("Wall Thickness L (m)", value=0.08, min_value=0.001)

        with col_c2:
            thot_val = st.number_input("Hot Surface Temp T1 (°C)", value=150.0)
            tcold_val = st.number_input("Cold Surface Temp T2 (°C)", value=25.0)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔥 Compute Convective Heat Loss"):
            try:
                q_watts = ThermalSystem.fourier_conduction(k_val, area_val, thick_val, thot_val, tcold_val)
                
                res_col1, res_col2 = st.columns(2)
                res_col1.metric("Heat Flow Rate (Q)", f"{q_watts:,.2f} Watts")
                res_col2.metric("Kilowatts (kW)", f"{q_watts/1000.0:,.3f} kW")
                
                st.success(f"✅ Calculation Successful! Heat transfer rate across wall is {q_watts/1000.0:.2f} kW.")
            except Exception as err:
                st.error(f"❌ Thermal Error: {err}")

    # --- TAB 2: TRANSIENT COOLING ---
    with tab_cooling:
        st.subheader("Newton's Law of Cooling Simulation")
        st.caption("Simulates dynamic body cooling over time: T(t) = T_ambient + (T_initial - T_ambient) · e^(-k·t)")

        c_cool1, c_cool2 = st.columns(2, gap="large")
        with c_cool1:
            t_initial = st.slider("Initial Hot Body Temp T0 (°C)", 50, 600, 250)
            t_ambient = st.slider("Ambient Temperature T_inf (°C)", -10, 60, 25)
        with c_cool2:
            cooling_k = st.slider("Cooling Coefficient k (1/min)", 0.01, 0.50, 0.06, step=0.01)
            duration_min = st.slider("Simulation Duration (Minutes)", 10, 180, 60)

        # Calculation & Plotting
        time_arr = np.linspace(0, duration_min, 200)
        temp_arr = ThermalSystem.newton_cooling(time_arr, t_initial, t_ambient, cooling_k)

        df_cool = pd.DataFrame({"Time (mins)": time_arr, "Temperature (°C)": temp_arr})

        fig_cool = px.line(
            df_cool, 
            x="Time (mins)", 
            y="Temperature (°C)",
            title="Transient Temperature Decay Curve",
            template="plotly_dark"
        )
        fig_cool.add_hline(y=t_ambient, line_dash="dash", line_color="#00cc66", annotation_text="Ambient Equilibrium")
        fig_cool.update_traces(line=dict(color="#ff9900", width=3))
        
        st.plotly_chart(fig_cool, use_container_width=True)

# ==============================================================================
# MODULE C: ROCK & FLUID DATA DASHBOARD
# ==============================================================================
elif page == "Module C: Rock & Fluid Data Dashboard":
    st.title("🪨 Module C: Rock & Fluid Data Dashboard")
    st.markdown("Upload petrophysical core logs or fluid datasets for exploratory analytics, quality filtering, and crossplotting.")
    st.markdown("---")

    # Sample Data Template Download Button
    sample_csv_text = "Sample_ID,Depth_m,Porosity_fraction,Permeability_mD,Water_Sat_fraction \nS-001,2150.5,0.18,45.2,0.35\nS-002,2152.0,0.22,120.5,0.28\nS-003,2153.5,0.15,15.8,0.42\nS-004,2155.0,0.25,210.0,0.22\nS-005,2156.5,0.12,5.1,0.55\nS-006,2158.0,0.20,88.4,0.31\nS-007,2159.5,0.08,0.9,0.68\nS-008,2161.0,0.24,175.3,0.25\nS-009,2162.5,0.19,62.0,0.33\nS-010,2164.0,0.14,11.4,0.48"
    
    st.download_button(
        label="📄 Download Sample Rock Log CSV (For Testing)",
        data=sample_csv_text,
        file_name="sample_petrophysics_log.csv",
        mime="text/csv"
    )

    uploaded_file = st.file_uploader("Upload Petrophysical / Reservoir Dataset (CSV)", type=["csv"])

    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            
            st.subheader("📊 Dataset Overview & Statistical Summary")
            t1, t2 = st.tabs(["👁️ Data Preview", "📈 Statistical Summary"])
            with t1:
                st.dataframe(df, use_container_width=True)
            with t2:
                st.dataframe(df.describe().T, use_container_width=True)

            num_cols = df.select_dtypes(include=[np.number]).columns.tolist()

            if len(num_cols) >= 2:
                st.markdown("---")
                st.subheader("🔍 Interactive Reservoir Quality Cutoff")
                
                c_f1, c_f2 = st.columns(2)
                with c_f1:
                    filter_col = st.selectbox("Property Cutoff Attribute", num_cols, index=0)
                with c_f2:
                    min_val, max_val = float(df[filter_col].min()), float(df[filter_col].max())
                    cutoff = st.slider(f"Filter records where {filter_col} ≥", min_val, max_val, min_val)

                filtered_df = df[df[filter_col] >= cutoff]
                st.info(f"Showing {len(filtered_df)} of {len(df)} sample records post-filter.")

                # Dual Visual Analytics
                st.markdown("---")
                st.subheader("📈 Petrophysical Crossplots & Distributions")
                
                col_chart1, col_chart2 = st.columns(2)
                
                with col_chart1:
                    x_axis = st.selectbox("Crossplot X-Axis", num_cols, index=0)
                    y_axis = st.selectbox("Crossplot Y-Axis", num_cols, index=min(1, len(num_cols)-1))
                    fig_scatter = px.scatter(
                        filtered_df, 
                        x=x_axis, 
                        y=y_axis, 
                        color=filter_col,
                        title=f"{y_axis} vs. {x_axis}",
                        template="plotly_dark"
                    )
                    st.plotly_chart(fig_scatter, use_container_width=True)

                with col_chart2:
                    hist_col = st.selectbox("Histogram Property", num_cols, index=0)
                    fig_hist = px.histogram(
                        filtered_df, 
                        x=hist_col, 
                        title=f"Distribution Frequency: {hist_col}",
                        template="plotly_dark",
                        color_discrete_sequence=['#0066cc']
                    )
                    st.plotly_chart(fig_hist, use_container_width=True)

                # Export Filtered Data
                st.markdown("---")
                st.download_button(
                    label="📥 Download Processed Dataset (CSV)",
                    data=filtered_df.to_csv(index=False),
                    file_name="filtered_reservoir_data.csv",
                    mime="text/csv"
                )

            else:
                st.warning("⚠️ Uploaded CSV must contain at least two numeric columns for interactive analysis.")

        except Exception as e:
            st.error(f"❌ CSV Processing Error: {e}")