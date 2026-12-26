select *
from {{ source('raw', 'air_quality') }}
qualify row_number() over (
    partition by city, observed_at
    order by ingest_date desc
) = 1