import numpy as np
import pandas as pd
from typing import Tuple, Dict

class Fluid:
    """Represents fluid physical properties."""
    
    PRESETS = {
        "Water (20°C)": {"density": 998.2, "viscosity": 0.001002},
        "Air (20°C)": {"density": 1.204, "viscosity": 1.825e-5},
        "Crude Oil (Light)": {"density": 850.0, "viscosity": 0.0075}
    }

    def init(self, name: str, density: float, viscosity: float):
        """
        Initialize fluid parameters.
        :param density: Density in kg/m³
        :param viscosity: Dynamic viscosity in Pa·s
        """
        if density <= 0 or viscosity <= 0:
            raise ValueError("Density and viscosity must be positive numbers.")
        self.name = name
        self.density = density
        self.viscosity = viscosity


class Pipe:
    """Performs fluid dynamics calculations in a cylindrical pipe."""
    
    def init(self, diameter: float, length: float, roughness: float):
        """
        :param diameter: Inner diameter in meters
        :param length: Pipe length in meters
        :param roughness: Absolute roughness in meters
        """
        if diameter <= 0 or length <= 0 or roughness < 0:
            raise ValueError("Dimensions must be positive; roughness non-negative.")
        self.D = diameter
        self.L = length
        self.e = roughness

    def calculate_flow(self, fluid: Fluid, flow_rate_m3s: float) -> Dict[str, float]:
        """
        Calculates flow velocity, Reynolds Number, Friction Factor, and Pressure Drop.
        Returns a dictionary of key engineering metrics.
        """
        if flow_rate_m3s <= 0:
            raise ValueError("Flow rate must be greater than zero.")

        # Area & Velocity
        area = np.pi * (self.D / 2)**2
        velocity = flow_rate_m3s / area
        
        # Reynolds Number
        reynolds = (fluid.density * velocity * self.D) / fluid.viscosity
        
        # Friction Factor (Swamee-Jain approximation for turbulent, 64/Re for laminar)
        if reynolds < 2300:
            f = 64 / reynolds
        else:
            # Swamee-Jain equation
            f = 0.25 / (np.log10( (self.e / (3.7 * self.D)) + (5.74 / (reynolds**0.9)) ) **2)
            
        # Darcy-Weisbach Pressure Drop (Pa)
        delta_p = f * (self.L / self.D) * (fluid.density * (velocity**2) / 2)
        
        return {
            "velocity": velocity,
            "reynolds": reynolds,
            "friction_factor": f,
            "delta_p_kPa": delta_p / 1000.0
        }


class ThermalSystem:
    """Handles heat conduction and dynamic cooling calculations."""

    @staticmethod
    def steady_state_conduction(k: float, area: float, thickness: float, t_inside: float, t_outside: float) -> float:
        """
        Fourier's Law for 1D heat conduction.
        Returns Heat Transfer Rate (Q) in Watts.
        """
        if thickness <= 0 or k <= 0 or area <= 0:
            raise ValueError("Conductivity, Area, and Thickness must be positive.")
        return k * area * (t_inside - t_outside) / thickness

    @staticmethod
    def newton_cooling_curve(t0: float, t_inf: float, k_coeff: float, time_max: float, points: int = 100) -> Tuple[np.ndarray, np.ndarray]:
        """
        Computes dynamic temperature curve over time using Newton's Law of Cooling.
        T(t) = T_inf + (T0 - T_inf) * exp(-k * t)
        """
        if k_coeff <= 0 or time_max <= 0:
            raise ValueError("Cooling coefficient and max time must be positive.")
            
        time_array = np.linspace(0, time_max, points)
        temp_array = t_inf + (t0 - t_inf) * np.exp(-k_coeff * time_array)
        return time_array, temp_array