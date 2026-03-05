"""
analysis.py
-----------
Core analysis module for the Uber NYC Pickup Trend Analysis project.
Produces all charts saved to outputs/figures/ and prints key statistics.

Usage
-----
    python src/analysis.py
"""

import os
import warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import seaborn as sns
from scipy import stats

warnings.filterwarnings("ignore")

# ── Style configuration ────────────────────────────────────────────────────────
PALETTE   = ["#1a1a2e", "#16213e", "#0f3460", "#e94560", "#f5a623", "#4ecdc4"]
ACCENT    = "#e94560"
BG        = "#0d1117"
GRID_CLR  = "#21262d"
TEXT_CLR  = "#e6edf3"
TICK_CLR  = "#8b949e"

def set_dark_style():
    plt.rcParams.update({
        "figure.facecolor":  BG,
        "axes.facecolor":    "#161b22",
        "axes.edgecolor":    GRID_CLR,
        "axes.labelcolor":   TEXT_CLR,
        "axes.titlecolor":   TEXT_CLR,
        "xtick.color":       TICK_CLR,
        "ytick.color":       TICK_CLR,
        "grid.color":        GRID_CLR,
        "grid.linewidth":    0.6,
        "text.color":        TEXT_CLR,
        "legend.facecolor":  "#161b22",
        "legend.edgecolor":  GRID_CLR,
        "font.family":       "DejaVu Sans",
        "font.size":         11,
        "axes.titlesize":    14,
        "axes.labelsize":    12,
    })

FIGS_DIR = "outputs/figures"
os.makedirs(FIGS_DIR, exist_ok=True)

DAY_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTH_LABELS = {4: "Apr", 5: "May", 6: "Jun", 7: "Jul", 8: "Aug", 9: "Sep"}


# ══════════════════════════════════════════════════════════════════════════════
# 1.  LOAD DATA
# ══════════════════════════════════════════════════════════════════════════════
def load_data(path: str = "data/uber_nyc_2014.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Date/Time"])
    df["hour"]       = df["Date/Time"].dt.hour
    df["dayofweek"]  = df["Date/Time"].dt.dayofweek
    df["month"]      = df["Date/Time"].dt.month
    df["week"]       = df["Date/Time"].dt.isocalendar().week.astype(int)
    df["date"]       = df["Date/Time"].dt.date
    df["day_name"]   = df["Date/Time"].dt.day_name()
    df["month_name"] = df["month"].map(MONTH_LABELS)
    df["is_weekend"] = df["dayofweek"] >= 5
    df["time_of_day"] = pd.cut(
        df["hour"],
        bins=[-1, 5, 11, 16, 20, 23],
        labels=["Late Night", "Morning", "Afternoon", "Evening", "Night"]
    )
    return df


# ══════════════════════════════════════════════════════════════════════════════
# 2.  CHART HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def savefig(name: str):
    path = os.path.join(FIGS_DIR, name)
    plt.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG)
    plt.close()
    print(f"  ✓ Saved → {path}")


def fmt_thousands(x, _):
    return f"{x/1000:.0f}K"


# ══════════════════════════════════════════════════════════════════════════════
# 3.  FIGURE 1 – Hourly Demand Distribution
# ══════════════════════════════════════════════════════════════════════════════
def fig_hourly_demand(df: pd.DataFrame):
    set_dark_style()
    hourly = df.groupby("hour").size().reset_index(name="pickups")

    fig, ax = plt.subplots(figsize=(12, 5))
    fig.patch.set_facecolor(BG)

    bars = ax.bar(hourly["hour"], hourly["pickups"],
                  color=ACCENT, alpha=0.85, width=0.7, zorder=3)

    # Highlight peak window
    peak_hours = hourly.loc[hourly["pickups"].idxmax(), "hour"]
    for bar, h in zip(bars, hourly["hour"]):
        if 17 <= h <= 20:
            bar.set_color("#f5a623")
            bar.set_alpha(1.0)

    ax.set_xlabel("Hour of Day (24-hr)")
    ax.set_ylabel("Total Pickups")
    ax.set_title("Pickup Volume by Hour of Day  |  Apr–Sep 2014", pad=16)
    ax.set_xticks(range(24))
    ax.set_xticklabels([f"{h:02d}:00" for h in range(24)],
                       rotation=45, ha="right", fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_thousands))
    ax.grid(axis="y", zorder=0)

    # Annotations
    ax.axvspan(16.5, 20.5, alpha=0.08, color="#f5a623", zorder=2)
    ax.text(18.5, hourly["pickups"].max() * 1.04, "Evening\nPeak",
            ha="center", color="#f5a623", fontsize=9, fontweight="bold")

    orange_patch = mpatches.Patch(color="#f5a623", label="Peak window (17:00–20:00)")
    red_patch    = mpatches.Patch(color=ACCENT,    label="Off-peak hours")
    ax.legend(handles=[orange_patch, red_patch], loc="upper left")

    plt.tight_layout()
    savefig("01_hourly_demand.png")


# ══════════════════════════════════════════════════════════════════════════════
# 4.  FIGURE 2 – Day-of-Week Heatmap (hour × day)
# ══════════════════════════════════════════════════════════════════════════════
def fig_heatmap_hour_day(df: pd.DataFrame):
    set_dark_style()
    pivot = df.groupby(["hour", "dayofweek"]).size().unstack(fill_value=0)
    pivot.columns = DAY_LABELS

    fig, ax = plt.subplots(figsize=(13, 7))
    fig.patch.set_facecolor(BG)

    sns.heatmap(
        pivot,
        cmap="YlOrRd",
        ax=ax,
        linewidths=0.4,
        linecolor="#0d1117",
        cbar_kws={"label": "Pickup Count", "shrink": 0.8},
        fmt="d",
    )
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Hour of Day")
    ax.set_title("Pickup Demand Heatmap  |  Hour × Day of Week", pad=16)
    ax.set_yticklabels([f"{h:02d}:00" for h in range(24)],
                       rotation=0, fontsize=8)

    plt.tight_layout()
    savefig("02_heatmap_hour_day.png")


# ══════════════════════════════════════════════════════════════════════════════
# 5.  FIGURE 3 – Monthly Trend (daily rolling avg)
# ══════════════════════════════════════════════════════════════════════════════
def fig_monthly_trend(df: pd.DataFrame):
    set_dark_style()
    daily = df.groupby("date").size().reset_index(name="pickups")
    daily["date"]    = pd.to_datetime(daily["date"])
    daily["rolling"] = daily["pickups"].rolling(7, center=True).mean()

    month_colors = dict(zip(sorted(df["month"].unique()),
                            ["#4ecdc4","#45b7d1","#96ceb4","#f5a623","#e94560","#a8e6cf"]))

    fig, ax = plt.subplots(figsize=(14, 5))
    fig.patch.set_facecolor(BG)

    # Raw daily bars
    for _, row in daily.iterrows():
        m = row["date"].month
        ax.bar(row["date"], row["pickups"],
               color=month_colors.get(m, ACCENT), alpha=0.35, width=0.9)

    # Rolling average
    ax.plot(daily["date"], daily["rolling"],
            color="white", linewidth=2, label="7-day rolling avg", zorder=5)

    ax.set_xlabel("Date")
    ax.set_ylabel("Daily Pickups")
    ax.set_title("Daily Pickup Volume with 7-Day Rolling Average  |  Apr–Sep 2014", pad=16)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_thousands))
    ax.grid(axis="y", zorder=0)

    patches = [mpatches.Patch(color=c, label=MONTH_LABELS[m])
               for m, c in month_colors.items()]
    patches.append(mpatches.Patch(color="white", label="7-day rolling avg"))
    ax.legend(handles=patches, ncol=3, fontsize=9, loc="upper left")

    plt.tight_layout()
    savefig("03_monthly_trend.png")


# ══════════════════════════════════════════════════════════════════════════════
# 6.  FIGURE 4 – Borough Share (pie + bar)
# ══════════════════════════════════════════════════════════════════════════════
def fig_borough_share(df: pd.DataFrame):
    set_dark_style()
    borough_counts = df["Borough"].value_counts()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor(BG)

    pal = ["#e94560","#f5a623","#4ecdc4","#45b7d1","#96ceb4","#a8e6cf"]

    # Donut
    wedges, texts, autotexts = ax1.pie(
        borough_counts.values,
        labels=borough_counts.index,
        autopct="%1.1f%%",
        colors=pal,
        startangle=140,
        pctdistance=0.80,
        wedgeprops={"linewidth": 2, "edgecolor": BG},
    )
    for t in texts:    t.set_color(TEXT_CLR)
    for t in autotexts: t.set_color("white"); t.set_fontweight("bold")
    centre = plt.Circle((0, 0), 0.55, fc=BG)
    ax1.add_patch(centre)
    ax1.text(0, 0, "Pickups\nby Zone", ha="center", va="center",
             color=TEXT_CLR, fontsize=11)
    ax1.set_title("Pickup Share by Borough / Zone", pad=14)

    # Horizontal bar
    bars = ax2.barh(borough_counts.index, borough_counts.values,
                    color=pal, alpha=0.9)
    ax2.set_xlabel("Total Pickups")
    ax2.set_title("Absolute Pickup Volume", pad=14)
    ax2.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_thousands))
    ax2.grid(axis="x", zorder=0)
    for bar, v in zip(bars, borough_counts.values):
        ax2.text(v + 150, bar.get_y() + bar.get_height() / 2,
                 f"{v:,}", va="center", fontsize=9, color=TEXT_CLR)

    plt.tight_layout()
    savefig("04_borough_share.png")


# ══════════════════════════════════════════════════════════════════════════════
# 7.  FIGURE 5 – Weather Impact on Ride Volume
# ══════════════════════════════════════════════════════════════════════════════
def fig_weather_impact(df: pd.DataFrame):
    set_dark_style()
    weather_order = ["Clear", "Cloudy", "Rain", "Heavy Rain", "Snow"]
    weather_counts = df["Weather"].value_counts().reindex(weather_order).dropna()
    weather_avg    = (df.groupby("Weather").size() /
                      df.groupby(["Weather", "date"]).ngroups  # approx daily avg
                      ).reindex(weather_order).dropna()

    # Per-day average (proper)
    daily_weather = df.groupby(["date", "Weather"]).size().reset_index(name="pickups")
    weather_daily_avg = daily_weather.groupby("Weather")["pickups"].mean().reindex(weather_order).dropna()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor(BG)

    clrs = ["#4ecdc4", "#45b7d1", "#f5a623", "#e94560", "#a8e6cf"]

    # Left: avg daily pickups
    ax = axes[0]
    bars = ax.bar(weather_daily_avg.index, weather_daily_avg.values, color=clrs, alpha=0.9)
    ax.set_xlabel("Weather Condition")
    ax.set_ylabel("Avg Daily Pickups")
    ax.set_title("Avg Daily Pickups by Weather Condition", pad=14)
    ax.grid(axis="y", zorder=0)
    base_val = weather_daily_avg["Clear"]
    for bar, v, wc in zip(bars, weather_daily_avg.values, weather_daily_avg.index):
        delta = ((v - base_val) / base_val) * 100
        sign  = "+" if delta >= 0 else ""
        ax.text(bar.get_x() + bar.get_width() / 2, v + 1,
                f"{sign}{delta:.0f}%", ha="center", fontsize=10,
                color="#f5a623" if delta > 5 else TEXT_CLR, fontweight="bold")

    # Right: surge rate by weather
    ax2 = axes[1]
    surge_rate = (df.groupby("Weather")["Surge"].mean() * 100).reindex(weather_order).dropna()
    ax2.bar(surge_rate.index, surge_rate.values, color=clrs, alpha=0.9)
    ax2.set_xlabel("Weather Condition")
    ax2.set_ylabel("Surge Pricing Rate (%)")
    ax2.set_title("Surge Pricing Activation Rate by Weather", pad=14)
    ax2.grid(axis="y", zorder=0)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))

    plt.tight_layout()
    savefig("05_weather_impact.png")


# ══════════════════════════════════════════════════════════════════════════════
# 8.  FIGURE 6 – Weekday vs Weekend Comparison
# ══════════════════════════════════════════════════════════════════════════════
def fig_weekday_weekend(df: pd.DataFrame):
    set_dark_style()
    wkd = df.groupby(["hour", "is_weekend"]).size().reset_index(name="pickups")

    fig, ax = plt.subplots(figsize=(13, 5))
    fig.patch.set_facecolor(BG)

    for flag, label, clr in [(False, "Weekday", "#4ecdc4"), (True, "Weekend", ACCENT)]:
        sub = wkd[wkd["is_weekend"] == flag]
        ax.plot(sub["hour"], sub["pickups"], marker="o", ms=5,
                linewidth=2.5, label=label, color=clr)
        ax.fill_between(sub["hour"], sub["pickups"], alpha=0.12, color=clr)

    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Avg Pickups")
    ax.set_title("Weekday vs Weekend Demand Profile by Hour", pad=16)
    ax.set_xticks(range(24))
    ax.set_xticklabels([f"{h:02d}:00" for h in range(24)],
                       rotation=45, ha="right", fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_thousands))
    ax.legend(fontsize=11)
    ax.grid(zorder=0)

    plt.tight_layout()
    savefig("06_weekday_weekend.png")


# ══════════════════════════════════════════════════════════════════════════════
# 9.  FIGURE 7 – Geospatial Density Scatter
# ══════════════════════════════════════════════════════════════════════════════
def fig_geo_scatter(df: pd.DataFrame):
    set_dark_style()
    sample = df.sample(n=min(15_000, len(df)), random_state=42)

    fig, ax = plt.subplots(figsize=(10, 11))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    scatter = ax.scatter(
        sample["Lon"], sample["Lat"],
        c=sample["hour"],
        cmap="plasma",
        s=3,
        alpha=0.4,
        linewidths=0,
    )
    cbar = plt.colorbar(scatter, ax=ax, pad=0.02)
    cbar.set_label("Hour of Day", color=TEXT_CLR)
    cbar.ax.yaxis.set_tick_params(color=TICK_CLR)
    plt.setp(plt.getp(cbar.ax.axes, "yticklabels"), color=TICK_CLR)

    ax.set_xlim(-74.25, -73.65)
    ax.set_ylim(40.49, 40.95)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_title("Geospatial Pickup Density  |  Coloured by Hour of Day", pad=16)
    ax.grid(alpha=0.2, zorder=0)

    # Borough labels
    for name, (lat_min, lat_max, lon_min, lon_max, _) in {
        "Manhattan":  (40.700, 40.880, -74.020, -73.907, 0),
        "Brooklyn":   (40.570, 40.740, -74.042, -73.833, 0),
        "Queens":     (40.541, 40.800, -73.962, -73.700, 0),
        "Bronx":      (40.785, 40.915, -73.934, -73.765, 0),
    }.items():
        ax.text((lon_min + lon_max) / 2, (lat_min + lat_max) / 2,
                name, ha="center", va="center",
                fontsize=8, color="white", alpha=0.55,
                fontweight="bold")

    plt.tight_layout()
    savefig("07_geo_scatter.png")


# ══════════════════════════════════════════════════════════════════════════════
# 10. FIGURE 8 – Base / Operator Market Share Over Time
# ══════════════════════════════════════════════════════════════════════════════
def fig_base_share(df: pd.DataFrame):
    set_dark_style()
    monthly_base = (df.groupby(["month_name", "Base"])
                      .size()
                      .reset_index(name="pickups"))
    month_order  = ["Apr", "May", "Jun", "Jul", "Aug", "Sep"]
    pivot        = monthly_base.pivot(index="month_name", columns="Base",
                                      values="pickups").reindex(month_order).fillna(0)
    pivot_pct    = pivot.div(pivot.sum(axis=1), axis=0) * 100

    fig, ax = plt.subplots(figsize=(12, 5))
    fig.patch.set_facecolor(BG)

    pal = ["#e94560", "#f5a623", "#4ecdc4", "#45b7d1", "#a8e6cf"]
    pivot_pct.plot(kind="bar", stacked=True, ax=ax, color=pal,
                   width=0.65, edgecolor=BG)
    ax.set_xlabel("Month")
    ax.set_ylabel("Share of Pickups (%)")
    ax.set_title("Monthly Market Share by Uber Base (Operator)", pad=16)
    ax.set_xticklabels(month_order, rotation=0)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.legend(title="Base Code", bbox_to_anchor=(1.01, 1), loc="upper left")
    ax.grid(axis="y", zorder=0)

    plt.tight_layout()
    savefig("08_base_market_share.png")


# ══════════════════════════════════════════════════════════════════════════════
# 11. FIGURE 9 – Trip Duration Distribution by Time-of-Day
# ══════════════════════════════════════════════════════════════════════════════
def fig_trip_duration(df: pd.DataFrame):
    set_dark_style()
    tod_order = ["Late Night", "Morning", "Afternoon", "Evening", "Night"]
    tod_clrs  = ["#a8e6cf", "#45b7d1", "#f5a623", ACCENT, "#4ecdc4"]

    fig, ax = plt.subplots(figsize=(13, 5))
    fig.patch.set_facecolor(BG)

    for tod, clr in zip(tod_order, tod_clrs):
        sub = df[df["time_of_day"] == tod]["Trip_Duration_Min"]
        sns.kdeplot(sub, ax=ax, label=tod, color=clr, linewidth=2, fill=True, alpha=0.15)

    ax.set_xlabel("Trip Duration (minutes)")
    ax.set_ylabel("Density")
    ax.set_title("Trip Duration Distribution by Time of Day", pad=16)
    ax.set_xlim(0, 70)
    ax.grid(axis="y", zorder=0)
    ax.legend(title="Time of Day")

    plt.tight_layout()
    savefig("09_trip_duration_tod.png")


# ══════════════════════════════════════════════════════════════════════════════
# 12. FIGURE 10 – Summary Dashboard (4-panel)
# ══════════════════════════════════════════════════════════════════════════════
def fig_dashboard(df: pd.DataFrame):
    set_dark_style()
    fig = plt.figure(figsize=(18, 10))
    fig.patch.set_facecolor(BG)
    fig.suptitle("Uber NYC Pickup Trends  |  Apr–Sep 2014  |  Executive Summary",
                 fontsize=16, color=TEXT_CLR, fontweight="bold", y=1.01)

    gs = fig.add_gridspec(2, 3, hspace=0.45, wspace=0.35)

    # Panel A – hourly
    ax1 = fig.add_subplot(gs[0, :2])
    hourly = df.groupby("hour").size()
    clrs_h = ["#f5a623" if 17 <= h <= 20 else ACCENT for h in range(24)]
    ax1.bar(range(24), hourly.values, color=clrs_h, alpha=0.88, width=0.7)
    ax1.set_title("A  |  Pickups by Hour")
    ax1.set_xticks(range(24))
    ax1.set_xticklabels([str(h) for h in range(24)], fontsize=8)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_thousands))
    ax1.grid(axis="y")

    # Panel B – borough bar
    ax2 = fig.add_subplot(gs[0, 2])
    bc   = df["Borough"].value_counts()
    pal  = ["#e94560","#f5a623","#4ecdc4","#45b7d1","#96ceb4","#a8e6cf"]
    ax2.barh(bc.index, bc.values, color=pal, alpha=0.9)
    ax2.set_title("B  |  Pickups by Borough")
    ax2.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_thousands))
    ax2.grid(axis="x")

    # Panel C – weekday heatmap
    ax3 = fig.add_subplot(gs[1, :2])
    pivot = df.groupby(["hour", "dayofweek"]).size().unstack(fill_value=0)
    pivot.columns = DAY_LABELS
    sns.heatmap(pivot, ax=ax3, cmap="YlOrRd", linewidths=0.3,
                linecolor=BG, cbar_kws={"shrink": 0.8},
                yticklabels=4)
    ax3.set_title("C  |  Demand Heatmap (Hour × Day)")
    ax3.tick_params(axis="y", labelsize=7, rotation=0)

    # Panel D – weather
    ax4 = fig.add_subplot(gs[1, 2])
    weather_order = ["Clear", "Cloudy", "Rain", "Heavy Rain", "Snow"]
    wd    = df.groupby(["date", "Weather"]).size().reset_index(name="p")
    wavg  = wd.groupby("Weather")["p"].mean().reindex(weather_order).dropna()
    ax4.bar(range(len(wavg)), wavg.values,
            color=["#4ecdc4","#45b7d1","#f5a623","#e94560","#a8e6cf"], alpha=0.9)
    ax4.set_xticks(range(len(wavg)))
    ax4.set_xticklabels(wavg.index, rotation=30, ha="right", fontsize=9)
    ax4.set_title("D  |  Avg Daily Pickups by Weather")
    ax4.grid(axis="y")

    plt.tight_layout()
    savefig("10_executive_dashboard.png")


# ══════════════════════════════════════════════════════════════════════════════
# 13.  PRINT KEY STATISTICS
# ══════════════════════════════════════════════════════════════════════════════
def print_stats(df: pd.DataFrame):
    print("\n" + "═"*60)
    print("  KEY STATISTICS")
    print("═"*60)
    print(f"  Total pickups analysed   : {len(df):>12,}")
    print(f"  Date range               : {df['Date/Time'].min().date()} → "
          f"{df['Date/Time'].max().date()}")
    print(f"  Top pickup hour          : {df.groupby('hour').size().idxmax():>12}:00")
    print(f"  Top borough              : {df['Borough'].value_counts().idxmax():>12}")
    print(f"  Surge pricing rate       : {df['Surge'].mean()*100:>11.1f}%")
    print(f"  Avg trip duration        : {df['Trip_Duration_Min'].mean():>10.1f} min")
    print(f"  Weekend vs weekday ratio : {(df['is_weekend'].sum()/len(df))*100:>10.1f}%")

    # T-test: weekend vs weekday daily pickups
    daily = df.groupby(["date", "is_weekend"]).size().reset_index(name="p")
    wkd   = daily[~daily["is_weekend"]]["p"]
    wke   = daily[ daily["is_weekend"]]["p"]
    t, p  = stats.ttest_ind(wkd, wke)
    print(f"\n  Weekday avg daily pickups: {wkd.mean():>10.0f}")
    print(f"  Weekend avg daily pickups: {wke.mean():>10.0f}")
    print(f"  T-test  p-value          : {p:>12.4f}  "
          f"({'significant' if p < 0.05 else 'not significant'} at α=0.05)")
    print("═"*60 + "\n")


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("\nLoading data …")
    df = load_data()
    print(f"  ✓ {len(df):,} rows loaded\n")

    print("Generating figures …")
    fig_hourly_demand(df)
    fig_heatmap_hour_day(df)
    fig_monthly_trend(df)
    fig_borough_share(df)
    fig_weather_impact(df)
    fig_weekday_weekend(df)
    fig_geo_scatter(df)
    fig_base_share(df)
    fig_trip_duration(df)
    fig_dashboard(df)

    print_stats(df)
    print("All figures saved to outputs/figures/")
