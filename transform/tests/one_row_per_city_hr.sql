select city, observed_at
from {{ ref('fact_air_q_hr') }}
group by city, observed_at
having count(*) > 1