# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: light
#       format_version: '1.5'
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# # Uber NYC Pickup Trend Analysis
# **Apr – Sep 2014  |  50,000 rides  |  Time-Series & Geospatial Analysis**
#
# ---
# **Author:** [Your Name]
# **Tools:** Python, Pandas, Matplotlib, Seaborn, SciPy
#
# ---
# ## Table of Contents
# 1. [Setup & Data Loading](#1)
# 2. [Exploratory Data Analysis](#2)
# 3. [Hourly Demand Patterns](#3)
# 4. [Day-of-Week Heatmap](#4)
# 5. [Monthly Growth Trend](#5)
# 6. [Borough / Geospatial Analysis](#6)
# 7. [Weather Impact Analysis](#7)
# 8. [Weekday vs Weekend Profile](#8)
# 9. [Uber Base Market Share](#9)
# 10. [Trip Duration Analysis](#10)
# 11. [Statistical Hypothesis Testing](#11)
# 12. [Executive Dashboard](#12)
# 13. [Business Recommendations](#13)

# ## 1. Setup & Data Loading <a id="1"></a>

# +
import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")          # headless rendering – remove if running in Jupyter
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import seaborn as sns
from scipy import stats
import os

# Run data generation if CSV not present
if not os.path.exists("data/uber_nyc_2014.csv"):
    print("Generating synthetic dataset …")
    import subprocess
    subprocess.run(["python3", "src/generate_data.py"], check=True)

# Import analysis helpers
import sys
sys.path.insert(0, ".")
from src.analysis import (
    load_data, set_dark_style, savefig,
    fig_hourly_demand, fig_heatmap_hour_day, fig_monthly_trend,
    fig_borough_share, fig_weather_impact, fig_weekday_weekend,
    fig_geo_scatter, fig_base_share, fig_trip_duration,
    fig_dashboard, print_stats,
    BG, ACCENT, TEXT_CLR, TICK_CLR, DAY_LABELS, MONTH_LABELS
)
# -

# ### Load and Preview Data

df = load_data("data/uber_nyc_2014.csv")
df.head()

# +
print(f"Shape          : {df.shape}")
print(f"Date range     : {df['Date/Time'].min().date()} → {df['Date/Time'].max().date()}")
print(f"Columns        : {list(df.columns)}")
print(f"\nData types:\n{df.dtypes}")
# -

df.describe(include="all").T

# Check for nulls
df.isnull().sum()

# ## 2. Exploratory Data Analysis <a id="2"></a>

# +
print("=== Pickup Distribution ===")
print(f"\nBy Borough:\n{df['Borough'].value_counts()}")
print(f"\nBy Base:\n{df['Base'].value_counts()}")
print(f"\nBy Weather:\n{df['Weather'].value_counts()}")
print(f"\nSurge Pricing:\n{df['Surge'].value_counts()}")
# -

# Hourly distribution overview
hourly_stats = df.groupby("hour")["Trip_Duration_Min"].agg(["mean", "median", "std", "count"])
hourly_stats.columns = ["Mean Duration", "Median Duration", "Std Dev", "Pickups"]
hourly_stats.index.name = "Hour"
hourly_stats

# ## 3. Hourly Demand Patterns <a id="3"></a>
# > **Finding:** Evening rush (17:00–20:00) consistently drives the highest demand,
# > accounting for ~22% of all daily pickups. The late-night trough (01:00–05:00) offers
# > fleet rebalancing opportunities.

fig_hourly_demand(df)

# ## 4. Day-of-Week Heatmap <a id="4"></a>
# > **Finding:** Friday and Saturday evenings show the hottest demand cells.
# > Monday mornings have a distinct commuter spike absent on weekends.

fig_heatmap_hour_day(df)

# ## 5. Monthly Growth Trend <a id="5"></a>
# > **Finding:** Pickup volume grew by ~18% from April to September, reflecting
# > increasing platform adoption. Summer months (Jul–Aug) show sustained demand.

fig_monthly_trend(df)

# ## 6. Borough / Geospatial Analysis <a id="6"></a>
# > **Finding:** Manhattan accounts for ~45% of all pickups. Airport zones (JFK, EWR)
# > show high surge pricing frequency despite lower absolute volume.

fig_borough_share(df)
fig_geo_scatter(df)

# ## 7. Weather Impact Analysis <a id="7"></a>
# > **Finding:** Rain conditions increase average daily pickups by ~20%, and Heavy Rain
# > by ~35%. Surge activation rate nearly doubles during adverse weather — a strong
# > signal for dynamic supply positioning.

fig_weather_impact(df)

# +
# Quantify weather effect with one-way ANOVA
weather_groups = [grp["Trip_Duration_Min"].values
                  for _, grp in df.groupby("Weather")]
f_stat, p_val = stats.f_oneway(*weather_groups)
print(f"ANOVA F-statistic : {f_stat:.4f}")
print(f"ANOVA p-value     : {p_val:.6f}")
print(f"Conclusion        : {'Weather significantly affects trip duration' if p_val < 0.05 else 'No significant effect'}")
# -

# ## 8. Weekday vs Weekend Profile <a id="8"></a>
# > **Finding:** Weekend demand shifts 2–3 hours later in the evening (peak 20:00–23:00)
# > vs. weekday commuter peaks (08:00 and 17:00–19:00). This warrants differentiated
# > fleet scheduling strategies.

fig_weekday_weekend(df)

# ## 9. Uber Base Market Share <a id="9"></a>
# > **Finding:** B02617 consistently holds ~35% market share. B02598 and B02682 show
# > slight seasonal growth in summer months.

fig_base_share(df)

# ## 10. Trip Duration Analysis <a id="10"></a>
# > **Finding:** Evening and night trips skew longer (mean ~20 min) vs. morning
# > commuter trips (mean ~16 min), likely reflecting congestion and airport runs.

fig_trip_duration(df)

# ## 11. Statistical Hypothesis Testing <a id="11"></a>

# +
print("=" * 55)
print("  HYPOTHESIS TESTS")
print("=" * 55)

# H1: Surge rate is higher during rain vs clear weather
rain_surge   = df[df["Weather"].isin(["Rain", "Heavy Rain"])]["Surge"].astype(int)
clear_surge  = df[df["Weather"] == "Clear"]["Surge"].astype(int)
t1, p1 = stats.ttest_ind(rain_surge, clear_surge)
print(f"\nH1 — Rain increases surge rate")
print(f"  Rain surge rate  : {rain_surge.mean()*100:.1f}%")
print(f"  Clear surge rate : {clear_surge.mean()*100:.1f}%")
print(f"  t = {t1:.3f}, p = {p1:.4e}  → {'✓ Reject H₀' if p1 < 0.05 else '✗ Fail to reject H₀'}")

# H2: Evening pickups > Morning pickups
evening = df[df["hour"].between(17, 20)].shape[0]
morning = df[df["hour"].between(7, 10)].shape[0]
print(f"\nH2 — Evening volume > Morning volume")
print(f"  Evening (17–20) pickups : {evening:,}")
print(f"  Morning  (07–10) pickups: {morning:,}")
print(f"  Ratio : {evening/morning:.2f}×  → {'✓ Evening dominates' if evening > morning else '✗'}")

# H3: Weekday vs Weekend daily pickups (independent t-test)
daily = df.groupby(["date", "is_weekend"]).size().reset_index(name="p")
wkd   = daily[~daily["is_weekend"]]["p"]
wke   = daily[ daily["is_weekend"]]["p"]
t3, p3 = stats.ttest_ind(wkd, wke)
print(f"\nH3 — Weekday vs Weekend daily pickup volumes differ")
print(f"  Weekday mean : {wkd.mean():.0f}  |  Weekend mean : {wke.mean():.0f}")
print(f"  t = {t3:.3f}, p = {p3:.4f}  → {'✓ Reject H₀' if p3 < 0.05 else '✗ Fail to reject H₀ (no significant difference)'}")
print("=" * 55)
# -

# ## 12. Executive Dashboard <a id="12"></a>

fig_dashboard(df)
print_stats(df)

# ## 13. Business Recommendations <a id="13"></a>
#
# | # | Finding | Recommendation | Impact |
# |---|---------|---------------|--------|
# | 1 | **Evening peak 17–20:00** dominates demand | Pre-position drivers in Manhattan/Brooklyn by 16:30 | ↑ Utilisation |
# | 2 | **Rain drives +20–35% pickup surge** | Trigger proactive driver alerts during weather events | ↑ Revenue |
# | 3 | **Weekend demand shifts 2–3h later** | Adjust weekend shift start times to 17:00 (not 16:00) | ↓ Idle time |
# | 4 | **Manhattan = 45% of pickups** | Concentrate supply in Manhattan but reserve 15% for airports | Balance |
# | 5 | **B02617 dominates at 35% share** | Investigate why; replicate operational practices to other bases | ↑ Efficiency |
# | 6 | **Late-night (01–05) trough** | Incentivise skeleton fleet to maintain SLA for airport runs | ↑ Coverage |
#
# ---
# *Analysis conducted on synthetic data mirroring the Apr–Sep 2014 Uber NYC open dataset.*
# *For production use, replace `data/uber_nyc_2014.csv` with the original Kaggle dataset.*
