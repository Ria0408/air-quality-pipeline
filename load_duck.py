import duckdb

con = duckdb.connect("air_quality.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS raw")

SOURCES = {
    "weather": [
        "temperature_2m", "relative_humidity_2m", "precipitation",
        "wind_speed_10m", "wind_direction_10m",
    ],
    "air_quality": [
        "pm2_5", "pm10", "nitrogen_dioxide", "sulphur_dioxide",
        "carbon_monoxide", "ozone", "us_aqi",
    ],
}

for table, variables in SOURCES.items():
    columns = ", ".join(f"unnest(hourly.{v}) AS {v}" for v in variables)

    con.execute(f"""
        CREATE OR REPLACE TABLE raw.{table} AS
        SELECT
            parse_filename(filename, true) AS city,
            ingest_date,
            unnest(hourly.time)::TIMESTAMP AS observed_at,
            {columns}
        FROM read_json('data/raw/{table}/*/*.json',
                       filename = true, hive_partitioning = true)
    """)

    rows = con.execute(f"SELECT count(*) FROM raw.{table}").fetchone()[0]
    print(f"raw.{table}: {rows} rows")

con.close()