import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load and combine one representative month per season
season_files = {
    "Winter (Jan)": "data/Jan_mbta.csv",
    "Spring (Apr)": "data/April_mbta.csv",
    "Summer (Jul)": "data/July_mbta.csv",
    "Fall (Oct)": "data/Oct_mbta.csv",
}

monthly_frames = []
for season_label, filepath in season_files.items():
    df = pd.read_csv(filepath, low_memory=False)
    df["season"] = season_label
    monthly_frames.append(df)

mbta_df = pd.concat(monthly_frames, ignore_index=True)

# 2. Load weather data
weather_df = pd.read_csv("data/weather.csv", low_memory=False)

# 3. Parse dates and filter to Weekdays only (Monday=0 to Friday=4)
mbta_df["dt"] = pd.to_datetime(mbta_df["service_date"])
mbta_df = mbta_df[mbta_df["dt"].dt.day_of_week < 5].copy()
mbta_df["date"] = mbta_df["dt"].dt.date

weather_df["date"] = pd.to_datetime(weather_df["DATE"]).dt.date

# 4. Clean daily NOAA weather metrics
weather_cols = [
    "date",
    "DailyAverageDryBulbTemperature",
    "DailyPrecipitation",
    "DailySnowfall",
    "DailySnowDepth",
]
daily_weather = (
    weather_df[weather_cols]
    .dropna(subset=["DailyAverageDryBulbTemperature"])
    .drop_duplicates(subset=["date"])
    .copy()
)

for col in ["DailySnowfall", "DailyPrecipitation", "DailyAverageDryBulbTemperature"]:
    daily_weather[col] = pd.to_numeric(daily_weather[col], errors="coerce").fillna(0)

# 5. Merge transit and weather data
merged_df = pd.merge(mbta_df, daily_weather, on="date", how="inner")
merged_df["headway_min"] = (
    pd.to_numeric(merged_df["headway_trunk_seconds"], errors="coerce") / 60.0
)

# Remove missing headways and overnight/extreme gaps (> 60 mins)
merged_df = merged_df.dropna(subset=["headway_min"])
merged_df = merged_df[(merged_df["headway_min"] > 0) & (merged_df["headway_min"] <= 60)]


# 6. Classify weather conditions
def classify_weather(row):
    if row["DailySnowfall"] >= 0.1:
        return "Snow (>= 0.1 in)"
    elif row["DailyPrecipitation"] >= 0.1:
        return "Rain (>= 0.1 in)"
    else:
        return "Dry / Clear"


merged_df["weather_type"] = merged_df.apply(classify_weather, axis=1)


# 7. Summarize by Season, Line, and Weather
def p90(x):
    return np.percentile(x, 90)


def gap_rate(x):
    return (x > 15).mean() * 100


season_order = ["Winter (Jan)", "Spring (Apr)", "Summer (Jul)", "Fall (Oct)"]
merged_df["season"] = pd.Categorical(
    merged_df["season"], categories=season_order, ordered=True
)

seasonal_summary = (
    merged_df.groupby(["season", "trunk_route_id", "weather_type"], observed=True)["headway_min"]
    .agg(
        trips="count",
        median_min="median",
        p90_min=p90,
        pct_over_15m=gap_rate,
    )
    .round(2)
)

print("\n--- Seasonal Weekday Reliability by Line & Weather ---")
print(seasonal_summary.to_string())
seasonal_summary.to_csv("seasonal_line_reliability_summary.csv")

# 8. Plot median headway across seasons by trunk line
season_line_median = (
    merged_df.groupby(["season", "trunk_route_id"], observed=True)["headway_min"]
    .median()
    .unstack("trunk_route_id")
)

ax = season_line_median.plot(
    kind="bar",
    figsize=(10, 5.5),
    edgecolor="black",
    width=0.75,
)

plt.title("MBTA Weekday Median Headways Across Seasons by Line", fontsize=13, fontweight="bold", pad=12)
plt.xlabel("Season", fontsize=11)
plt.ylabel("Median Headway (Minutes)", fontsize=11)
plt.xticks(rotation=0)
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.legend(title="Trunk Line", frameon=True)
plt.tight_layout()

plt.savefig("mbta_seasonal_reliability.png", dpi=300)
print("\nSaved chart to: mbta_seasonal_reliability.png")
print("Saved table to: seasonal_line_reliability_summary.csv")
