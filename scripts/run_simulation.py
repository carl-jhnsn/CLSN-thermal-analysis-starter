import argparse
import os
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from envelope_calc import WallLayer, calculate_wall_u_value, steady_state_heat_loss_w

# Update this path or set ENERGYPLUS_DIR to your local EnergyPlus installation
ENERGYPLUS_DIR = Path(os.getenv("ENERGYPLUS_DIR", "C:/EnergyPlusV26-2-0"))
ENERGYPLUS_EXE = ENERGYPLUS_DIR / ("energyplus.exe" if sys.platform == "win32" else "energyplus")

DEFAULT_IDF = Path("models/sample_single_zone.idf")
DEFAULT_EPW = Path("weather/sample_weather.epw")
SAMPLE_CSV = Path("results/sample_eplusout.csv")
OUTPUT_DIR = Path("outputs")


def run_energyplus(idf_path: Path, epw_path: Path, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(ENERGYPLUS_EXE),
        "--weather", str(epw_path),
        "--output-directory", str(out_dir),
        "--readvars",
        str(idf_path),
    ]
    subprocess.run(cmd, check=True)
    return out_dir / "eplusout.csv"


def analyze_and_plot(csv_path: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(csv_path)
    df.columns = [c.strip() for c in df.columns]

    out_col = next((c for c in df.columns if "Outdoor Air Drybulb Temperature" in c), None)
    zone_col = next((c for c in df.columns if "Zone Mean Air Temperature" in c), None)

    print(f"Loaded {len(df)} records from {csv_path}")
    if out_col and zone_col:
        print(f"Outdoor temp (min / mean / max): {df[out_col].min():.1f} / {df[out_col].mean():.1f} / {df[out_col].max():.1f} C")
        print(f"Zone temp    (min / mean / max): {df[zone_col].min():.1f} / {df[zone_col].mean():.1f} / {df[zone_col].max():.1f} C")

        plt.figure(figsize=(10, 4.5))
        plt.plot(range(len(df)), df[out_col], label="Outdoor Drybulb Temp (°C)", linewidth=1.8)
        plt.plot(range(len(df)), df[zone_col], label="Zone Mean Air Temp (°C)", linewidth=1.8)
        plt.title("Outdoor vs. Indoor Zone Air Temperature")
        plt.xlabel("Timestep Index (Hours)")
        plt.ylabel("Temperature (°C)")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plot_file = out_dir / "temperature_profile.png"
        plt.savefig(plot_file, dpi=150)
        plt.close()
        print(f"Saved plot: {plot_file}")

    wall_layers = [
        WallLayer("Concrete_150mm", 0.15, 1.75),
        WallLayer("XPS_Insulation_80mm", 0.08, 0.034),
        WallLayer("Gypsum_Plaster_15mm", 0.015, 0.40),
    ]
    u_val = calculate_wall_u_value(wall_layers)
    q_loss = steady_state_heat_loss_w(u_val, area_m2=84.0, delta_t_k=15.0)
    print(f"Envelope check -> U-value: {u_val:.3f} W/(m2*K), 84 m2 wall heat loss (dT=15 K): {q_loss:.1f} W")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run EnergyPlus simulation and analyze thermal results.")
    parser.add_argument("--idf", type=Path, default=DEFAULT_IDF, help="Path to .idf model")
    parser.add_argument("--epw", type=Path, default=DEFAULT_EPW, help="Path to .epw weather file")
    parser.add_argument("--sample", action="store_true", help="Analyze bundled sample CSV without calling EnergyPlus")
    args = parser.parse_args()

    if args.sample or not ENERGYPLUS_EXE.exists() or not args.idf.exists() or not args.epw.exists():
        print("Running in sample/offline mode using results/sample_eplusout.csv...")
        analyze_and_plot(SAMPLE_CSV, OUTPUT_DIR)
        return

    csv_out = run_energyplus(args.idf, args.epw, OUTPUT_DIR)
    analyze_and_plot(csv_out, OUTPUT_DIR)


if __name__ == "__main__":
    main()
