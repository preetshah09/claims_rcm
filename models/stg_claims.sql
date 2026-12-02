select claim_id, payer, service_date, substr(cast(service_date as varchar),1,7) as service_month,
       charge_cents, claim_status, denial_reason, as_of_day-service_day as age_days
from {{ ref('raw_claims') }}
