select *
from {{ source('raw', 'weather') }}
qualify row_number() over (
    partition by city, observed_at
    order by ingest_date desc
) = 1