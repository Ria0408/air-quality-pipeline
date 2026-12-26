{{ config(materialized='table') }}

select distinct
    observed_at::date as date_day,
    year(observed_at) as year,
    month(observed_at) as month,
    case
        when month(observed_at) in (12, 1, 2) then 'Winter'
        when month(observed_at) in (3, 4, 5) then 'Summer'
        when month(observed_at) in (6, 7, 8, 9) then 'Monsoon'
        else 'Post-monsoon'
    end as season
from {{ ref('stg_air_q') }}