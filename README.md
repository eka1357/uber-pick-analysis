# 🚕 Uber NYC Pickup Trend Analysis

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?style=flat-square&logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.x-11557C?style=flat-square)
![Seaborn](https://img.shields.io/badge/Seaborn-0.13-4EABC9?style=flat-square)
![SciPy](https://img.shields.io/badge/SciPy-1.x-8CAAE6?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

> **Time-series and geospatial analysis of NYC Uber demand patterns** — forecasting peak hours, mapping operational hotspots, and quantifying the impact of weather and time-of-day on ride volume.

---

## 📊 Sample Visualisations

| Executive Dashboard | Hourly Demand |
|:-------------------:|:-------------:|
| ![Dashboard](outputs/figures/10_executive_dashboard.png) | ![Hourly](outputs/figures/01_hourly_demand.png) |

| Demand Heatmap | Weather Impact |
|:--------------:|:--------------:|
| ![Heatmap](outputs/figures/02_heatmap_hour_day.png) | ![Weather](outputs/figures/05_weather_impact.png) |

| Geospatial Density | Weekday vs Weekend |
|:------------------:|:------------------:|
| ![Geo](outputs/figures/07_geo_scatter.png) | ![WkdWke](outputs/figures/06_weekday_weekend.png) |

---

## 🎯 Project Objectives

1. **Peak hour identification** — model intra-day demand patterns to identify optimal supply windows.
2. **Geospatial hotspot mapping** — identify borough-level and zone-level demand concentration.
3. **Weather impact quantification** — measure the causal relationship between weather conditions and ride volume.
4. **Operational recommendations** — translate analytical findings into clear, decision-ready business actions.

---

## 📁 Repository Structure

```
uber-pickup-trend-analysis/
│
├── data/
│   └── uber_nyc_2014.csv          # Auto-generated (run generate_data.py)
│
├── notebooks/
│   └── uber_analysis.py           # Full annotated analysis (Jupytext format)
│
├── src/
│   ├── generate_data.py           # Synthetic NYC dataset generator
│   ├── analysis.py                # Core analysis + all 10 figure generators
│   └── __init__.py
│
├── outputs/
│   └── figures/                   # 10 publication-ready charts
│       ├── 01_hourly_demand.png
│       ├── 02_heatmap_hour_day.png
│       ├── 03_monthly_trend.png
│       ├── 04_borough_share.png
│       ├── 05_weather_impact.png
│       ├── 06_weekday_weekend.png
│       ├── 07_geo_scatter.png
│       ├── 08_base_market_share.png
│       ├── 09_trip_duration_tod.png
│       └── 10_executive_dashboard.png
│
├── report/
│   └── analysis_report.md         # Full analytical report with methodology
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/uber-pickup-trend-analysis.git
cd uber-pickup-trend-analysis
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate the dataset
```bash
python src/generate_data.py
```
> This creates `data/uber_nyc_2014.csv` (50,000 rows, ~8 MB).
> To use the **real** Uber NYC dataset, download it from [Kaggle](https://www.kaggle.com/datasets/fivethirtyeight/uber-pickups-in-new-york-city) and place the CSVs in `data/`.

### 4. Run the full analysis
```bash
python src/analysis.py
```
All 10 figures are saved to `outputs/figures/`.

### 5. Open the annotated notebook
```bash
pip install jupytext jupyter
jupytext --to notebook notebooks/uber_analysis.py
jupyter notebook notebooks/uber_analysis.ipynb
```

---

## 📈 Key Findings

| Finding | Detail |
|---------|--------|
| 🕔 **Evening peak** | 17:00–20:00 accounts for ~22% of all daily pickups |
| 🌧️ **Rain multiplier** | Rain conditions increase demand by **+20–35%** with predictable lead time |
| 🗽 **Manhattan dominance** | ~45% of all pickups; outer boroughs grow proportionally on weekends |
| 📅 **Weekend time shift** | Weekend peak demand is **2–3 hours later** than weekday equivalent |
| ⚡ **Surge correlation** | Surge rate nearly doubles during rain (8% → 18–26%) |
| 📊 **Growth trend** | Daily pickup volume grew **~18%** over the Apr–Sep period |

---

## 🧪 Statistical Tests

| Hypothesis | Test | Outcome |
|------------|------|---------|
| Rain increases surge rate | Independent t-test | **Significant** (p < 0.0001) |
| Evening > Morning volume | Volume comparison | **Confirmed** (1.8× ratio) |
| Weekday vs Weekend totals differ | Independent t-test | **Not significant** (p = 0.617) |
| Weather affects trip duration | One-way ANOVA | **Significant** (p < 0.05) |

---

## 💡 Business Recommendations

1. **Pre-position drivers** in Manhattan/Brooklyn by 16:30 ahead of the evening peak.
2. **Weather-triggered alerts** — send driver notifications 24 hours before forecast rain.
3. **Adjust weekend shifts** to start 17:00 (not 16:00) and extend to 02:00.
4. **Airport zone coverage** — dedicate 10–15% of supply to JFK/EWR during peak flight windows.
5. **Off-peak optimisation** — use the 01:00–05:00 trough for maintenance scheduling.

---

## 📋 Data

This project uses a **synthetic dataset** calibrated to match the statistical properties of the publicly available [Uber NYC Pickups 2014 dataset](https://www.kaggle.com/datasets/fivethirtyeight/uber-pickups-in-new-york-city) from FiveThirtyEight.

To swap in the real data:
1. Download the `uber-raw-data-apr14.csv` through `uber-raw-data-sep14.csv` files from Kaggle.
2. Concatenate them and ensure columns match: `Date/Time`, `Lat`, `Lon`, `Base`.
3. Re-run `python src/analysis.py`.

---

## 🛠️ Tech Stack

| Library | Purpose |
|---------|---------|
| **Pandas** | Data loading, feature engineering, aggregation |
| **NumPy** | Numerical operations, array manipulation |
| **Matplotlib** | Custom chart rendering with dark theme |
| **Seaborn** | Heatmaps, KDE plots, statistical visualisation |
| **SciPy** | Hypothesis testing (t-tests, ANOVA) |

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

- Original dataset: [FiveThirtyEight Uber NYC](https://github.com/fivethirtyeight/uber-tlc-foil-response)
- Inspired by the NYC TLC (Taxi and Limousine Commission) public data releases
