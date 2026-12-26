import duckdb

con = duckdb.connect("air_quality.duckdb")

con.execute("""
    CREATE OR REPLACE TABLE raw.openaq_pm25 AS
    WITH files AS (
        SELECT ingest_date, unnest(results) AS r
        FROM read_json('data/raw/openaq/*/*.json', hive_partitioning = true)
    )
    SELECT
        date_trunc('hour', left(r.period.datetimeFrom.local::VARCHAR, 19)::TIMESTAMP) AS observed_at,
        r.value AS station_pm25
    FROM files
    WHERE r.value >= 0
    QUALIFY row_number() OVER (PARTITION BY observed_at ORDER BY ingest_date DESC) = 1
""")

con.sql("""
    SELECT
        count(*) AS matched_hours,
        round(avg(station_pm25), 1) AS station_avg,
        round(avg(pm2_5), 1) AS model_avg,
        round(avg(pm2_5 - station_pm25), 1) AS bias,
        round(avg(abs(pm2_5 - station_pm25)), 1) AS avg_abs_error,
        round(corr(pm2_5, station_pm25), 2) AS correlation
    FROM raw.openaq_pm25
    JOIN fact_air_q_hr USING (observed_at)
    WHERE city = 'delhi' AND pm2_5 IS NOT NULL
""").show()