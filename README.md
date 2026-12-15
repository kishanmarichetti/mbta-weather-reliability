# MBTA Weekday Headway Reliability & Boston Weather Across Seasons (2024)

## Overview
An empirical analysis of weekday headway reliability across MBTA rapid transit and light rail trunk lines (**Blue, Green, Mattapan, Orange, Red**) paired with daily weather observations from NOAA (Boston Logan Airport) across four seasonal sample months in 2024: **January** (Winter), **April** (Spring), **July** (Summer), and **October** (Fall).

## Key Figure
![MBTA Weekday Median Headways Across Seasons by Line](mbta_seasonal_reliability.png)

## Key Findings (`headway_trunk_seconds` converted to minutes)
- **Red Line reliability improved substantially by Fall:** Across January, April, and July, Red Line 90th-percentile headways ranged from **17.65 to 19.08 minutes** with **18.67% to 22.45%** of intervals exceeding 15 minutes across dry, rain, and snow conditions. By October, median headway fell to **6.85–7.43 minutes** and intervals over 15 minutes dropped to **6.31%–9.24%**, consistent with major 2024 corridor slow-zone lifting and track work.
- **Blue Line is the most consistent line:** Across all four seasons, Blue Line maintains low median headways (**5.42–7.05 minutes**) and low rates of intervals above 15 minutes (**1.45%–4.94%**).
- **Seasonal service changes matter alongside weather:** Green Line weekday trip counts and frequency expand noticeably from January into April, July, and October, underscoring why raw headway comparisons must account for schedule/service regimes as well as precipitation.

## Methodology & Data Cleaning
1. **Seasonal Sampling & Weekday Filter:** Combined `Jan_mbta.csv`, `April_mbta.csv`, `July_mbta.csv`, and `Oct_mbta.csv` and restricted analysis to weekdays (`Monday–Friday`) to separate regular weekday operations from weekend schedules.
2. **Weather Cleaning & Alignment:** Merged daily NOAA weather metrics (`DailyAverageDryBulbTemperature`, `DailyPrecipitation`, `DailySnowfall`, `DailySnowDepth`) by calendar date, coercing non-numeric/trace flags safely, and classifying days into **Snow (`>= 0.1 in`)**, **Rain (`>= 0.1 in`)**, or **Dry / Clear**.
3. **Reliability Metrics:** Dropped missing headways and intervals above 60 minutes (such as overnight gaps), then computed **trip counts**, **median headway**, **90th-percentile headway (`p90`)**, and **share of headways > 15 minutes**.

## Limitations & Future Work
- **One sample month per season:** Using single representative months (`Jan`, `Apr`, `Jul`, `Oct`) captures seasonal variation efficiently but does not cover all 12 months.
- **Daily weather vs. sub-daily operations:** Daily precipitation/snowfall totals do not pinpoint exact storm hours or track/signal incidents. Comparing actual headways against scheduled GTFS headways and evaluating rush-hour windows are strong next steps.

## Reproducibility
```bash
py analysis.py
```
