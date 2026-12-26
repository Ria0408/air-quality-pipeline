select max(observed_at) as latest
from {{ ref('fact_air_q_hr') }}
having max(observed_at) < current_date - interval 2 day