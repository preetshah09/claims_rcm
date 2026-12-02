select service_month as month,payer,aging_bucket as category,sum(balance_cents) as balance_cents
from {{ ref('claim_financials') }} where balance_cents>0 group by service_month,payer,aging_bucket
