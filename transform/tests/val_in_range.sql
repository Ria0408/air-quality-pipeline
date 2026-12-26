select *
from {{ ref('fact_air_q_hr') }}
where pm2_5 < 0
   or pm10 < 0
   or relative_humidity_2m not between 0 and 100
   or temperature_2m not between -10 and 55