{{ config(materialized='table') }}

with rolling as (
    select
        *,
        case when count(ozone) over w >= 6 then avg(ozone) over w end as o3_8h,
        case when count(carbon_monoxide) over w >= 6
             then avg(carbon_monoxide) over w / 1000 end as co_8h  -- mg/m3
    from {{ ref('fact_air_q_hr') }}
    window w as (partition by city order by observed_at
                 range between interval 7 hours preceding and current row)
),

daily as (
    select
        city, date_day,
        case when count(pm2_5) >= 16 then avg(pm2_5) end as pm25,
        case when count(pm10) >= 16 then avg(pm10) end as pm10,
        case when count(nitrogen_dioxide) >= 16 then avg(nitrogen_dioxide) end as no2,
        case when count(sulphur_dioxide) >= 16 then avg(sulphur_dioxide) end as so2,
        case when count(o3_8h) >= 16 then max(o3_8h) end as o3,
        case when count(co_8h) >= 16 then max(co_8h) end as co
    from rolling
    group by city, date_day
),

long as (
    unpivot daily on pm25, pm10, no2, so2, o3, co
    into name pollutant value conc
),

-- upper limits of the six bands; the last one is my assumed cap
limits(pollutant, c) as (
    values
    ('pm25', [0, 30, 60, 90, 120, 250, 380]),
    ('pm10', [0, 50, 100, 250, 350, 430, 510]),
    ('no2',  [0, 40, 80, 180, 280, 400, 520]),
    ('so2',  [0, 40, 80, 380, 800, 1600, 2400]),
    ('o3',   [0, 50, 100, 168, 208, 748, 1288]),
    ('co',   [0, 1, 2, 10, 17, 34, 51])
),

bands as (
    select
        pollutant,
        c[n] as c_lo, c[n + 1] as c_hi,
        [0, 50, 100, 200, 300, 400, 500][n] as i_lo,
        [0, 50, 100, 200, 300, 400, 500][n + 1] as i_hi
    from limits, range(1, 7) t(n)
),

sub_index as (
    select
        city, date_day, pollutant,
        least(500, i_lo + (i_hi - i_lo) * (conc - c_lo) / (c_hi - c_lo)) as idx
    from long
    join bands using (pollutant)
    where conc >= c_lo
    qualify row_number() over (
        partition by city, date_day, pollutant order by c_lo desc
    ) = 1
)

select
    city, date_day,
    round(max(idx)) as cpcb_aqi_est,
    arg_max(pollutant, idx) as main_pollutant
from sub_index
group by city, date_day
having count(*) >= 3
   and count(*) filter (where pollutant in ('pm25', 'pm10')) >= 1