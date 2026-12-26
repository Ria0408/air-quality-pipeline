{{ config(
    materialized='incremental',
    incremental_strategy='delete+insert',
    unique_key=['city', 'observed_at']
) }}

with joined as (
    select
        a.*,
        w.temperature_2m,
        w.relative_humidity_2m,
        w.precipitation,
        w.wind_speed_10m,
        w.wind_direction_10m,
        a.observed_at::date as date_day,
        greatest(a.ingest_date, w.ingest_date) as loaded_date
    from {{ ref('stg_air_q') }} a
    left join {{ ref('stg_weather') }} w
        using (city, observed_at)
)

select * exclude (ingest_date)
from joined
{% if is_incremental() %}
where loaded_date >= (select max(loaded_date) from {{ this }})
{% endif %}