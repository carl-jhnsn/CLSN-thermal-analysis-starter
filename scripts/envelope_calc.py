from dataclasses import dataclass
from typing import List


@dataclass
class WallLayer:
    name: str
    thickness_m: float
    conductivity_w_mk: float

    @property
    def thermal_resistance(self) -> float:
        if self.conductivity_w_mk <= 0:
            raise ValueError(f"Conductivity must be positive for layer '{self.name}'.")
        return self.thickness_m / self.conductivity_w_mk


def calculate_wall_u_value(
    layers: List[WallLayer],
    r_si: float = 0.13,
    r_se: float = 0.04,
) -> float:
    """Calculate overall thermal transmittance U (W/m2-K) for a multi-layer wall."""
    total_r = r_si + r_se + sum(layer.thermal_resistance for layer in layers)
    return 1.0 / total_r


def steady_state_heat_loss_w(u_value_w_m2k: float, area_m2: float, delta_t_k: float) -> float:
    """Calculate steady-state conductive heat transfer Q = U * A * dT (Watts)."""
    return u_value_w_m2k * area_m2 * delta_t_k


if __name__ == "__main__":
    insulated_wall = [
        WallLayer("Concrete_150mm", thickness_m=0.15, conductivity_w_mk=1.75),
        WallLayer("XPS_Insulation_80mm", thickness_m=0.08, conductivity_w_mk=0.034),
        WallLayer("Gypsum_Plaster_15mm", thickness_m=0.015, conductivity_w_mk=0.40),
    ]
    u_val = calculate_wall_u_value(insulated_wall)
    q_loss = steady_state_heat_loss_w(u_val, area_m2=84.0, delta_t_k=15.0)
    print(f"Wall U-value: {u_val:.3f} W/(m2*K)")
    print(f"Heat loss across 84 m2 at dT = 15 K: {q_loss:.1f} W")
