"""
generate_data.py
----------------
Generates a synthetic Uber NYC pickup dataset that mirrors the statistical
properties of the publicly available Apr–Sep 2014 Uber NYC dataset.

Usage
-----
    python src/generate_data.py

Outputs
-------
    data/uber_nyc_2014.csv   ~50 000-row synthetic dataset
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

SEED = 42
rng = np.random.default_rng(SEED)

# ── NYC borough bounding boxes (lat_min, lat_max, lon_min, lon_max) ────────────
NYC_ZONES = {
    "Manhattan":    (40.700, 40.880, -74.020, -73.907, 0.45),
    "Brooklyn":     (40.570, 40.740, -74.042, -73.833, 0.18),
    "Queens":       (40.541, 40.800, -73.962, -73.700, 0.14),
    "Bronx":        (40.785, 40.915, -73.934, -73.765, 0.10),
    "JFK Airport":  (40.620, 40.655, -73.810, -73.752, 0.08),
    "EWR Airport":  (40.677, 40.704, -74.196, -74.158, 0.05),
}

WEATHER_CONDITIONS = ["Clear", "Cloudy", "Rain", "Heavy Rain", "Snow"]
WEATHER_WEIGHTS    = [0.45,    0.28,    0.17,   0.06,          0.04]

N_ROWS = 50_000


def _hour_weights() -> np.ndarray:
    """Demand curve: low overnight, morning spike, lunch dip, evening peak."""
    base = np.array([
        0.20, 0.12, 0.10, 0.09, 0.10, 0.20,   # 00–05
        0.45, 0.90, 1.00, 0.75, 0.65, 0.70,   # 06–11
        0.80, 0.72, 0.68, 0.70, 0.80, 0.95,   # 12–17
        1.00, 0.95, 0.85, 0.70, 0.55, 0.35,   # 18–23
    ])
    return base / base.sum()


def _weather_multiplier(weather: str) -> float:
    return {"Clear": 1.0, "Cloudy": 0.95, "Rain": 1.20,
            "Heavy Rain": 1.35, "Snow": 0.75}[weather]


def generate_dataset() -> pd.DataFrame:
    print("Generating synthetic Uber NYC dataset …")

    # ── Date range: Apr–Sep 2014 ───────────────────────────────────────────────
    start = datetime(2014, 4, 1)
    end   = datetime(2014, 9, 30, 23, 59, 59)
    total_seconds = int((end - start).total_seconds())

    timestamps = [start + timedelta(seconds=int(s))
                  for s in rng.integers(0, total_seconds, N_ROWS)]
    timestamps.sort()

    df = pd.DataFrame({"Date/Time": timestamps})
    df["Date/Time"] = pd.to_datetime(df["Date/Time"])
    df["hour"]      = df["Date/Time"].dt.hour
    df["dayofweek"] = df["Date/Time"].dt.dayofweek   # 0=Mon
    df["month"]     = df["Date/Time"].dt.month
    df["date"]      = df["Date/Time"].dt.date

    # ── Spatial: assign borough with weighted random choice ───────────────────
    zone_names    = list(NYC_ZONES.keys())
    zone_weights  = np.array([NYC_ZONES[z][4] for z in zone_names])
    zone_weights /= zone_weights.sum()
    zone_idx      = rng.choice(len(zone_names), size=N_ROWS, p=zone_weights)

    lats, lons = [], []
    for i, zi in enumerate(zone_idx):
        lat_min, lat_max, lon_min, lon_max, _ = NYC_ZONES[zone_names[zi]]
        lats.append(rng.uniform(lat_min, lat_max))
        lons.append(rng.uniform(lon_min, lon_max))

    df["Lat"]    = lats
    df["Lon"]    = lons
    df["Borough"] = [zone_names[zi] for zi in zone_idx]

    # ── Weather: assign per-day, then apply ride-volume noise ─────────────────
    unique_dates = df["date"].unique()
    date_weather = {d: rng.choice(WEATHER_CONDITIONS, p=WEATHER_WEIGHTS)
                    for d in unique_dates}
    df["Weather"] = df["date"].map(date_weather)

    # ── Base (Uber B/W) and surge flag ────────────────────────────────────────
    hour_w   = _hour_weights()
    df["Base"] = rng.choice(
        ["B02512", "B02598", "B02617", "B02682", "B02764"],
        size=N_ROWS,
        p=[0.10, 0.25, 0.35, 0.20, 0.10]
    )
    # Surge more likely during peak hours + bad weather
    peak_mask   = df["hour"].isin(range(17, 21))
    weather_bad = df["Weather"].isin(["Rain", "Heavy Rain"])
    surge_prob  = np.where(peak_mask & weather_bad, 0.55,
                  np.where(peak_mask, 0.30,
                  np.where(weather_bad, 0.20, 0.08)))
    df["Surge"] = rng.random(N_ROWS) < surge_prob

    # ── Trip duration (minutes) ───────────────────────────────────────────────
    base_duration = rng.normal(18, 8, N_ROWS).clip(3, 75)
    df["Trip_Duration_Min"] = np.round(
        base_duration * np.where(df["Surge"], 1.15, 1.0), 1
    )

    df = df.drop(columns=["date"])
    print(f"  ✓ {len(df):,} rows generated across {df['Borough'].nunique()} zones")
    return df


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = generate_dataset()
    out = "data/uber_nyc_2014.csv"
    df.to_csv(out, index=False)
    print(f"  ✓ Saved → {out}")
    print(df.head())
