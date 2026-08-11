"""
Core Engineering Calculation Engine
----------------------------------
Contains Object-Oriented Programming (OOP) classes and static methods 
for fluid mechanics, pipeline hydraulics, thermal conduction, and dynamic cooling.
"""

import math
import numpy as np


class Fluid:
    """
    Represents physical properties of a fluid medium.
    Includes built-in preset constants for standard fluids.
    """
    PRESETS = {
        "Water (20°C)": {"density": 998.2, "viscosity": 0.001002},
        "Air (20°C, 1 atm)": {"density": 1.204, "viscosity": 0.00001825},
        "Crude Oil (API 30)": {"density": 875.0, "viscosity": 0.015000},
        "Glycerine (20°C)": {"density": 1261.0, "viscosity": 1.412000},
    }

    def __init__(self, name: str, density: float, viscosity: float):
        """
        Initializes a Fluid object with density (kg/m³) and dynamic viscosity (Pa·s).
        """
        if density <= 0:
            raise ValueError("Fluid density must be greater than zero.")
        if viscosity <= 0:
            raise ValueError("Fluid dynamic viscosity must be greater than zero.")

        self.name = str(name)
        self.density = float(density)      # kg/m^3
        self.viscosity = float(viscosity)  # Pa·s or kg/(m·s)

    @classmethod
    def from_preset(cls, preset_name: str):
        """
        Factory method to instantiate a Fluid directly from predefined preset data.
        """
        if preset_name in cls.PRESETS:
            data = cls.PRESETS[preset_name]
            return cls(preset_name, data["density"], data["viscosity"])
        raise ValueError(f"Preset fluid '{preset_name}' is not recognized in system database.")

    def kinematic_viscosity(self) -> float:
        """Computes kinematic viscosity ν = μ / ρ in m²/s."""
        return self.viscosity / self.density


class Pipe:
    """
    Represents a circular pipe segment and evaluates fluid flow hydraulics.
    """
    def __init__(self, diameter: float, length: float, roughness: float = 0.000045):
        """
        Initializes Pipe dimensions in standard SI units (meters).
        Default roughness = 0.000045 m (commercial steel).
        """
        if diameter <= 0:
            raise ValueError("Pipe inner diameter must be strictly positive.")
        if length <= 0:
            raise ValueError("Pipe segment length must be strictly positive.")
        if roughness < 0:
            raise ValueError("Absolute roughness cannot be negative.")

        self.diameter = float(diameter)    # meters
        self.length = float(length)        # meters
        self.roughness = float(roughness)  # meters

    @property
    def area(self) -> float:
        """Cross-sectional flow area in m²."""
        return math.pi * ((self.diameter / 2.0) ** 2)

    def calculate_flow(self, fluid: Fluid, flow_rate_m3s: float) -> dict:
        """
        Computes flow velocity, Reynolds Number (Re), Darcy friction factor (f),
        and frictional pressure drop (ΔP) using Darcy-Weisbach & Swamee-Jain equations.
        """
        if flow_rate_m3s <= 0:
            raise ValueError("Volumetric flow rate must be greater than zero.")

        # 1. Flow Velocity (v = Q / A)
        velocity = flow_rate_m3s / self.area

        # 2. Reynolds Number (Re = ρ * v * D / μ)
        reynolds = (fluid.density * velocity * self.diameter) / fluid.viscosity

        # 3. Flow Regime & Darcy Friction Factor (f)
        if reynolds < 2300:
            flow_regime = "Laminar"
            friction_factor = 64.0 / reynolds
        else:
            flow_regime = "Turbulent"
            # Swamee-Jain Equation for explicit turbulent friction factor approximation
            rel_roughness = self.roughness / self.diameter
            term1 = rel_roughness / 3.7
            term2 = 5.74 / (reynolds ** 0.9)
            friction_factor = 0.25 / (math.log10(term1 + term2) ** 2)

        # 4. Darcy-Weisbach Head & Pressure Loss: ΔP = f * (L / D) * (0.5 * ρ * v²)
        pressure_drop_pa = friction_factor * (self.length / self.diameter) * (0.5 * fluid.density * (velocity ** 2))
        pressure_drop_bar = pressure_drop_pa / 1e5

        return {
            "velocity": velocity,
            "reynolds": reynolds,
            "regime": flow_regime,
            "friction_factor": friction_factor,
            "pressure_drop_pa": pressure_drop_pa,
            "pressure_drop_bar": pressure_drop_bar
        }


class ThermalSystem:
    """
    Provides mathematical models for steady-state conduction and dynamic transient cooling.
    """

    @staticmethod
    def fourier_conduction(k: float, area: float, length: float, temp_hot: float, temp_cold: float) -> float:
        """
        Calculates steady-state 1D heat conduction rate via Fourier's Law:
        Q = k * A * (T_hot - T_cold) / L
        """
        if k <= 0:
            raise ValueError("Thermal conductivity (k) must be greater than zero.")
        if area <= 0:
            raise ValueError("Surface area (A) must be greater than zero.")
        if length <= 0:
            raise ValueError("Material thickness (L) must be greater than zero.")

        delta_t = temp_hot - temp_cold
        return (k * area * delta_t) / length

    @staticmethod
    def newton_cooling(time_array: np.ndarray, temp_initial: float, temp_ambient: float, cooling_constant: float) -> np.ndarray:
        """
        Simulates transient temperature decay via Newton's Law of Cooling:
        T(t) = T_ambient + (T_initial - T_ambient) * exp(-k * t)
        """
        if cooling_constant <= 0:
            raise ValueError("Cooling rate coefficient (k) must be strictly positive.")

        return temp_ambient + (temp_initial - temp_ambient) * np.exp(-cooling_constant * time_array)    