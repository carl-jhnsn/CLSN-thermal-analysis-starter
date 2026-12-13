import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from envelope_calc import WallLayer, calculate_wall_u_value, steady_state_heat_loss_w


class TestEnvelopeCalc(unittest.TestCase):
    def test_u_value_insulated_wall(self):
        layers = [
            WallLayer("Concrete_150mm", 0.15, 1.75),
            WallLayer("XPS_Insulation_80mm", 0.08, 0.034),
            WallLayer("Gypsum_Plaster_15mm", 0.015, 0.40),
        ]
        u_val = calculate_wall_u_value(layers)
        self.assertAlmostEqual(u_val, 0.378, places=3)

    def test_heat_loss_calculation(self):
        q = steady_state_heat_loss_w(u_value_w_m2k=0.40, area_m2=50.0, delta_t_k=10.0)
        self.assertAlmostEqual(q, 200.0, places=2)


if __name__ == "__main__":
    unittest.main()
