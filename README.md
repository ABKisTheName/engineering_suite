# ⚙️ Fluid Flow & Heat Transfer Engineering Suite

A complete, interactive multi-page web application built with Python and Streamlit for mechanical, chemical, and petroleum engineering calculations. This application provides real-time modeling for fluid hydraulics, thermal conduction/cooling, and reservoir data exploration.

🔗 Live Application URL: [https://engineeringsuite-zcrftjabd9fcbb2sxphtxf.streamlit.app](https://engineeringsuite-zcrftjabd9fcbb2sxphtxf.streamlit.app)  
📁 GitHub Repository: [https://github.com/ABKisTheName/engineering_suite](https://github.com/ABKisTheName/engineering_suite)

---

## 🚀 Application Modules

### 🌊 Module A: Pipe Flow Analyser
* Fluid Properties: Auto-populates density and viscosity for common fluids (Water, Air, Crude Oil) or accepts custom user-defined inputs.
* Hydraulics Solver: Computes flow velocity, Reynolds Number ($Re$), friction factor ($f$), and pressure drop ($\Delta P$) across user-specified pipe dimensions ($D, L, \epsilon$).
* Flow Regimes: Handles both laminar ($Re < 2300$) and turbulent regimes using the Swamee-Jain equation.
* Visuals & Export: Interactive system curve plot ($\Delta P$ vs. Flow Rate) with CSV export functionality.

### 🔥 Module B: Heat Transfer Calculator
* 1D Conduction: Solves steady-state Fourier’s Law across flat surfaces based on thermal conductivity ($k$), thickness ($L$), surface area ($A$), and temperature differentials ($\Delta T$).
* Transient Cooling: Simulates dynamic body cooling over time using Newton's Law of Cooling.
* Interactive Controls: Dynamic sliders dynamically update cooling response curves in real time.

### 🪨 Module C: Rock & Fluid Data Dashboard
* Data Ingestion: Upload and preview CSV datasets containing rock/petrophysical or fluid properties.
* Interactive Filtering: Filter records dynamically based on numerical properties (e.g., Porosity $\ge X\%$).
* Analytics & Plots: Histogram distribution plots, crossplots (e.g., Porosity vs. Permeability), and instant CSV data export.

---

## 🛠️ Tech Stack & OOP Design

* Language: Python 3.9+
* Frontend / Web Framework: Streamlit
* Data Handling & Math: Pandas, NumPy
* Interactive Plotting: Plotly Express
* OOP Architecture: Logic encapsulated inside engineering.py (Fluid, Pipe, and ThermalSystem classes) with standard docstrings and robust input validation.

---

## 🤖 AI Usage Log & Verification

This project utilized AI assistance for code structuring, equation implementation, and UI layout optimization. Every snippet was manually verified against standard engineering reference hand calculations.

| AI Prompt / Assistance Goal | AI Generation Output | Manual Verification & Correction Performed |
| :--- | :--- | :--- |
| 1. Swamee-Jain Friction Equation | Single-line mathematical equation string. | Identified missing outer grouping parentheses in log denominator; refactored equation into explicit step variables (term1, term2) to avoid runtime evaluation errors and verified against hand calculations. |
| 2. Heat Transfer Functions | Base formula logic for Fourier and Newton models. | Added physical input validation (preventing negative area/thickness division-by-zero crashes) and styled Plotly annotation lines for ambient temperature limits. |
| 3. Streamlit Data Visualizations | Standard plotting loops and raw CSV exporter. | Upgraded charts to native Plotly responsive graphs with real-time slider callbacks and added dynamic CSV download buttons. |

---

## 💻 How to Run Locally

1. Clone the repository:
   `bash
   git clone [https://github.com/ABKisTheName/engineering_suite.git](https://github.com/ABKisTheName/engineering_suite.git)
   cd engineering_suite