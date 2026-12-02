select payment_id, claim_id, payer, payment_date, substr(cast(payment_date as varchar),1,7) as payment_month, amount_cents
from {{ ref('raw_payments') }}
