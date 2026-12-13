# EnergyPlus Building Thermal & Envelope Toolkit

A complete, ready-to-run building thermal analysis repository built around [EnergyPlus](https://github.com/NatLabRockies/EnergyPlus). It includes a sample single-zone building model (`.idf`), weather data (`.epw`), IDF inspection tools, envelope $U$-value and insulation thickness comparison scripts, and automated temperature profile plotting.

## Repository Structure
```text
├── models/
│   └── sample_single_zone.idf       # Single-zone insulated building model with low-E glazing & internal gains
├── weather/
│   └── sample_weather.epw           # Sample 48-hour hourly EPW weather file
├── results/
│   └── sample_eplusout.csv          # Sample hourly simulation CSV output for immediate testing
├── outputs/
│   ├── temperature_profile.png      # Generated outdoor vs. indoor air temperature chart
│   ├── insulation_comparison.csv    # Tabulated U-values and heat loss across XPS thicknesses
│   └── insulation_comparison.png    # Comparison bar chart of wall U-value & conductive heat loss
├── scripts/
│   ├── envelope_calc.py             # Thermal resistance (R), U-value, and Q = U * A * dT functions
│   ├── insulation_study.py          # Parametric comparison across XPS insulation thicknesses (0–160 mm)
│   ├── idf_inspector.py             # Parser to list materials, constructions, and building surfaces in an IDF
│   └── run_simulation.py            # Main simulation runner (EnergyPlus CLI or offline --sample mode)
├── tests/
│   └── test_envelope_calc.py        # Unit tests for U-value and conductive heat loss calculations
├── requirements.txt
└── .gitignore
```

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the thermal simulation analysis (works immediately in sample mode):**
   ```bash
   python scripts/run_simulation.py --sample
   ```

3. **Run the parametric insulation thickness study:**
   ```bash
   python scripts/insulation_study.py
   ```

4. **Inspect the building model geometry, constructions, and materials:**
   ```bash
   python scripts/idf_inspector.py --idf models/sample_single_zone.idf
   ```

5. **Run unit tests:**
   ```bash
   python -m unittest discover -s tests
   ```

## Running with a Local EnergyPlus Engine
1. Install EnergyPlus from [NatLabRockies/EnergyPlus Releases](https://github.com/NatLabRockies/EnergyPlus/releases).
2. Set the `ENERGYPLUS_DIR` environment variable (or update `ENERGYPLUS_DIR` in `scripts/run_simulation.py`).
3. Execute a live EnergyPlus run:
   ```bash
   python scripts/run_simulation.py --idf models/sample_single_zone.idf --epw weather/sample_weather.epw
   ```
