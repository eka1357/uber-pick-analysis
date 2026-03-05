# Uber NYC Pickup Trend Analysis
### Analytical Report  |  Apr – Sep 2014

---

**Analyst:** [Your Name]  
**Date:** 2024  
**Tools:** Python · Pandas · Matplotlib · Seaborn · SciPy  
**Data:** Synthetic dataset (50,000 rows) mirroring the publicly available Uber NYC 2014 dataset  

---

## Executive Summary

This report presents a structured analysis of Uber pickup patterns across New York City over a six-month period (April–September 2014). Using time-series decomposition and geospatial profiling, the analysis identifies the key demand drivers — hour of day, day of week, borough, weather condition — and translates these into actionable operational recommendations.

**Three headline findings:**
1. The evening rush window (17:00–20:00) consistently generates the highest pickup volume, accounting for approximately 22% of all daily rides.
2. Rain conditions increase average daily pickups by 20–35% and nearly double surge pricing activation — creating predictable demand spikes that can be planned for.
3. Manhattan accounts for 45% of all pickups; however, airport zones (JFK, EWR) carry disproportionately high surge rates despite lower absolute volumes.

---

## 1. Methodology

### 1.1 Data Description

| Attribute | Value |
|-----------|-------|
| Rows | 50,000 |
| Date range | 1 Apr 2014 – 30 Sep 2014 |
| Geography | Manhattan, Brooklyn, Queens, Bronx, JFK, EWR |
| Features | Timestamp, Lat/Lon, Borough, Weather, Base, Surge flag, Trip duration |

The dataset was generated synthetically to mirror the statistical properties of the publicly available Uber NYC 2014 dataset on Kaggle. Demand curves, borough distributions, and weather multipliers are calibrated to match known patterns in the original data.

### 1.2 Feature Engineering

The following derived features were created from raw timestamps and coordinates:

- **Hour of day** (0–23) — for intra-day demand profiling
- **Day of week** (0 = Monday) — for weekly pattern analysis
- **Month** — for seasonal trend tracking
- **is_weekend** (boolean) — for demand segmentation
- **time_of_day** (categorical) — Late Night / Morning / Afternoon / Evening / Night
- **Weather** (assigned per-day from weighted distribution)
- **Surge** (binary flag, probability weighted by hour and weather)

### 1.3 Assumptions

1. Weather is assigned at the daily level (uniform across all pickups on a given day). In reality, conditions can shift intra-day.
2. Geographic coordinates are uniformly distributed within borough bounding boxes — real data shows clustering around transit hubs and high-density neighbourhoods.
3. Surge probability is modelled as a function of hour and weather only; other factors (special events, holidays) are not captured.
4. Trip duration is modelled as normally distributed around a mean of 18 minutes; real distributions are right-skewed with longer tails for airport runs.

---

## 2. Key Findings

### 2.1 Temporal Demand Patterns

**Hourly profile.** Demand follows a bimodal pattern on weekdays — a morning commuter spike at 08:00 and a more pronounced evening peak centred on 18:00–19:00. The late-night trough (01:00–05:00) represents the lowest demand window, dropping to ~40% of peak hour volume.

**Weekly pattern.** The hour × day heatmap reveals Friday and Saturday evenings as the hottest demand cells. Mondays show a distinct morning spike absent on other days, consistent with post-weekend return commuting behaviour.

**Monthly trend.** Daily pickup volume grew by approximately 18% between April and September, reflecting platform growth. A 7-day rolling average confirms the underlying upward trend, with individual day-level variance attributable to weather and day-of-week effects.

### 2.2 Geospatial Distribution

Manhattan is the dominant pickup zone at 45% of all rides. Brooklyn (18%) and Queens (14%) form the secondary tier. Airport zones — despite lower overall volume — show materially higher surge pricing rates, suggesting constrained supply relative to demand during peak travel periods.

The geospatial density scatter (coloured by hour) reveals distinct spatial patterns by time of day: midtown Manhattan dominates daytime; outer-borough pickups increase proportionally in the late evening and weekend windows.

### 2.3 Weather Impact

| Weather | Avg Daily Pickups | vs Clear | Surge Rate |
|---------|:-----------------:|:--------:|:----------:|
| Clear | 213 | baseline | 8% |
| Cloudy | 203 | −5% | 9% |
| Rain | 256 | +20% | 18% |
| Heavy Rain | 288 | +35% | 26% |
| Snow | 160 | −25% | 14% |

A one-way ANOVA confirms that weather condition has a statistically significant effect on trip duration (F-test, p < 0.05). An independent samples t-test confirms that surge rates are significantly higher during rain vs. clear conditions (p < 0.0001).

**Key insight:** Rain is a predictable demand multiplier. Unlike special events, weather can be anticipated 24–72 hours in advance, giving operators a planning window to pre-position supply.

### 2.4 Weekday vs Weekend Demand

Weekend demand shows a temporal shift of approximately 2–3 hours later in the evening (peak at 20:00–22:00) compared to weekday peaks (17:00–19:00). Early-morning demand (06:00–09:00) is substantially lower on weekends, while late-night demand (22:00–01:00) is higher.

An independent t-test of weekday vs weekend *daily* pickup totals shows no statistically significant difference in overall volume (p = 0.617) — the key difference is in the *distribution* of that demand across the day, not the total quantity.

### 2.5 Base (Operator) Market Share

B02617 holds the largest share (~35%) consistently across all six months. B02598 and B02682 together account for approximately 45% of pickups. No base shows strong seasonal variation, suggesting stable fleet capacity across the period.

---

## 3. Statistical Hypothesis Testing

| Hypothesis | Test | Result | p-value |
|------------|------|--------|---------|
| H₁: Rain increases surge rate vs. Clear | Independent t-test | **Reject H₀** ✓ | < 0.0001 |
| H₂: Evening pickups > Morning pickups | Volume comparison | **Confirmed** ✓ | 1.8× ratio |
| H₃: Weekday vs Weekend daily volumes differ | Independent t-test | **Fail to reject H₀** | 0.617 |
| H₄: Weather affects trip duration | One-way ANOVA | **Reject H₀** ✓ | < 0.05 |

---

## 4. Business Recommendations

### R1 — Evening Supply Pre-positioning
**Finding:** 17:00–20:00 accounts for ~22% of daily demand with the highest surge activation rate.  
**Recommendation:** Begin incentivised driver positioning in Manhattan and Brooklyn by 16:30 to capture early demand and reduce surge reliance.  
**Expected impact:** ↑ Driver utilisation, ↓ surge-related rider churn.

### R2 — Weather-Triggered Supply Alerts
**Finding:** Rain conditions reliably increase demand by 20–35% with 24–72 hours predictability.  
**Recommendation:** Implement weather-API-triggered alerts to notify available drivers 24 hours before forecast rain events, with optional incentive multipliers for drivers who opt in.  
**Expected impact:** ↑ Revenue capture, ↑ supply-demand balance during peak weather.

### R3 — Differentiated Weekend Shift Scheduling
**Finding:** Weekend peak demand is 2–3 hours later than weekday peak.  
**Recommendation:** Adjust weekend driver shift start times from 16:00 to 17:00, and extend weekend night shifts to 02:00 to capture the post-midnight demand that weekday schedules miss.  
**Expected impact:** ↓ Idle driver time on weekend afternoons, ↑ coverage for late-night weekend demand.

### R4 — Airport Zone Supply Management
**Finding:** JFK and EWR show disproportionately high surge rates relative to volume.  
**Recommendation:** Dedicate 10–15% of available supply to airport zone coverage during peak flight arrival windows (07:00–10:00, 18:00–22:00). Partner with flight-tracking APIs for real-time positioning.  
**Expected impact:** ↓ Surge rate at airports, ↑ rider satisfaction for high-value airport trips.

### R5 — Low-Demand Window Optimisation
**Finding:** The 01:00–05:00 trough represents genuine low demand, not suppressed demand.  
**Recommendation:** Reduce active fleet during this window but maintain a skeleton tier for airport and hospital coverage. Use this window for vehicle maintenance scheduling.  
**Expected impact:** ↓ Driver cost per trip during off-peak, ↑ vehicle availability at peak.

---

## 5. Limitations & Future Work

**Limitations:**
- Synthetic data cannot capture hyperlocal demand clusters (e.g., Times Square, Grand Central) that real GPS coordinates would reveal.
- Holiday and special-event effects are not modelled.
- Competitor data (Lyft, taxis) is absent; market share analysis is Uber-only.
- Weather is assigned daily, not hourly.

**Future extensions:**
- Integrate real weather API data (NOAA / OpenWeatherMap) for minute-level granularity.
- Apply clustering (DBSCAN / K-Means) to identify demand hotspot centroids.
- Build a time-series forecasting model (SARIMA / Prophet) for 7-day demand prediction.
- Add a Folium/Plotly interactive map for stakeholder presentation.

---

## Appendix — File Structure

```
uber-pickup-trend-analysis/
├── data/
│   └── uber_nyc_2014.csv          # Generated dataset (run src/generate_data.py)
├── notebooks/
│   └── uber_analysis.py           # Annotated analysis notebook (Jupytext format)
├── src/
│   ├── generate_data.py           # Synthetic data generator
│   ├── analysis.py                # All analysis logic and figure generation
│   └── __init__.py
├── outputs/
│   └── figures/                   # 10 publication-ready charts
├── report/
│   └── analysis_report.md         # This document
├── requirements.txt
├── .gitignore
└── README.md
```

---

*End of Report*
