# India Air Quality Pipeline

A data pipeline that collects weather and air quality data for 10 Indian cities, models it with dbt, tests it, and estimates a daily CPCB-style Air Quality Index (AQI).

**Cities:** Delhi, Mumbai, Lucknow, Kolkata, Chennai, Bengaluru, Hyderabad, Ahmedabad, Pune, Jaipur

## Questions it is built to answer

- Which cities are the most polluted?
- How does pollution change by season?
- How does temperature relate to pollution?

## Architecture

```
Open-Meteo APIs -> raw JSON (date partitioned) -> DuckDB -> dbt models -> dbt tests
```

GitHub Actions is scheduled to run the pipeline daily at 02:30 UTC (8:00 AM IST).

**Tools:** Python, DuckDB, dbt-core, GitHub Actions

## Data

| Source | Data | Use |
|---|---|---|
| Open-Meteo Weather and Archive APIs | Hourly temperature, humidity, precipitation, wind speed and direction | Pipeline |
| Open-Meteo Air Quality API | Hourly PM2.5, PM10, NO2, SO2, CO, O3, US AQI (modelled) | Pipeline |
| OpenAQ | Hourly station PM2.5 | One-off validation |

- A one-time backfill loads about 3 years of history.
- Each daily run fetches the past 7 days again, so later revisions are picked up.
- Failed requests are retried.

## Measured, modelled or calculated?

| Type | Values | Where |
|---|---|---|
| Measured (station) | PM2.5 for one Delhi station | `raw.openaq_pm25.station_pm25` |
| Modelled (Open-Meteo) | All weather and pollutant values | `fact_air_q_hr` |
| Calculated by Open-Meteo from modelled values | US AQI | `fact_air_q_hr.us_aqi` |
| Calculated by this project | Estimated CPCB AQI and main pollutant | `fct_aqi_daily` |
| Calculated by this project | Year, month, season | `dim_date` |
| Calculated by this project | Bias, mean absolute error, correlation | `compare_delhi.py` |

Station data is used only for validation. None of it feeds the fact tables or the estimated AQI.

## Data model

| Model | One row per | Notes |
|---|---|---|
| `stg_weather`, `stg_air_q` | City and hour | Keeps the latest copy of each hour |
| `fact_air_q_hr` | City and hour | Incremental (`delete+insert`) |
| `dim_city` | City | |
| `dim_date` | Date | Year, month, season |
| `fct_aqi_daily` | City and day | Estimated AQI and main pollutant |

## Data quality

Ten dbt tests cover missing values, uniqueness, city relationships, one row per city per hour, value ranges (PM, humidity, temperature) and freshness (about 2 days).

The freshness test caught a real bug: air quality files were being saved to the wrong folder, so recent data was silently left out while ingestion and load both reported success.

## Estimated AQI

Each pollutant gets a sub-index, and the highest one is the day's AQI.

- PM2.5, PM10, NO2, SO2: daily average (at least 16 hourly values)
- O3, CO: highest 8-hour rolling average of the day
- At least 3 pollutants are required, including PM2.5 or PM10

This is **not the official CPCB AQI**. It uses modelled data and leaves out ammonia and lead. The top limit of the highest band is an assumed cap.

## Model vs station check

PM2.5 for Delhi, compared with the Major Dhyan Chand National Stadium monitor (OpenAQ location 6929) over 133 matched hours in December 2026:

| Station average | Model average | Bias | Mean absolute error | Correlation |
|---|---|---|---|---|
| 213.0 µg/m³ | 173.1 µg/m³ | -39.9 µg/m³ | 80.5 µg/m³ | 0.45 |

This is one station over about a week, so it does not describe the model's accuracy everywhere.

## Run it locally

```bash
pip install -r requirements.txt
python backfill.py
python ingest_weather.py
python ingest_air.py
python load_duck.py
cd transform
dbt run
dbt test
```

For the station comparison, set the `OPENAQ_API_KEY` environment variable, then run these from the project root:

```bash
python ingest_openaq.py
python compare_delhi.py
```

## Limitations

- Air quality values are model estimates, not station measurements.
- Modelled ozone sets the estimated AQI in several cities and has not been validated.
- Station data has missing hours.
- History comes from Open-Meteo's archive API and daily weather from its forecast API.
- GitHub Actions cache carries data between runs. It is not permanent storage; if cleared, the backfill runs again.

## Next steps

- Streamlit dashboard
- Compare more stations and pollutants
