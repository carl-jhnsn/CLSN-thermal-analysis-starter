from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

from envelope_calc import WallLayer, calculate_wall_u_value, steady_state_heat_loss_w


def compare_insulation_thicknesses(
    thicknesses_mm=(0, 40, 80, 120, 160),
    wall_area_m2: float = 84.0,
    delta_t_k: float = 15.0,
    heating_hours_per_year: float = 1800.0,
) -> pd.DataFrame:
    """Compare U-value, peak conductive heat loss, and annual heating energy across XPS thicknesses."""
    rows = []
    for t_mm in thicknesses_mm:
        layers = [
            WallLayer("Concrete_150mm", thickness_m=0.15, conductivity_w_mk=1.75),
        ]
        if t_mm > 0:
            layers.append(WallLayer(f"XPS_{t_mm}mm", thickness_m=t_mm / 1000.0, conductivity_w_mk=0.034))
        layers.append(WallLayer("Gypsum_Plaster_15mm", thickness_m=0.015, conductivity_w_mk=0.40))

        u_val = calculate_wall_u_value(layers)
        q_loss_w = steady_state_heat_loss_w(u_val, wall_area_m2, delta_t_k)
        annual_kwh = (q_loss_w * heating_hours_per_year) / 1000.0
        rows.append(
            {
                "xps_thickness_mm": t_mm,
                "u_value_w_m2k": round(u_val, 3),
                "heat_loss_w": round(q_loss_w, 1),
                "annual_wall_loss_kwh": round(annual_kwh, 1),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    df = compare_insulation_thicknesses()
    print(df.to_string(index=False))

    csv_out = out_dir / "insulation_comparison.csv"
    df.to_csv(csv_out, index=False)

    fig, ax1 = plt.subplots(figsize=(8.5, 4.5))
    labels = [f"{t} mm" for t in df["xps_thickness_mm"]]
    bars = ax1.bar(labels, df["u_value_w_m2k"], color="#2b5c8f", width=0.5, label="U-value (W/m²·K)")
    ax1.set_ylabel("Wall U-value [W/(m²·K)]", color="#2b5c8f")
    ax1.set_xlabel("XPS Insulation Thickness")
    ax1.set_title("Effect of XPS Insulation Thickness on Wall U-Value & Conductive Heat Loss")
    ax1.grid(axis="y", alpha=0.3)

    for bar, u_val, q_w in zip(bars, df["u_value_w_m2k"], df["heat_loss_w"]):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.08,
            f"U={u_val:.2f}\n({q_w:.0f} W)",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )

    ax1.set_ylim(0, df["u_value_w_m2k"].max() * 1.25)
    plt.tight_layout()
    chart_path = out_dir / "insulation_comparison.png"
    plt.savefig(chart_path, dpi=150)
    plt.close()
    print(f"Saved {csv_out} and {chart_path}")


if __name__ == "__main__":
    main()
