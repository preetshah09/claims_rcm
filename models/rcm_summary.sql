select service_month as month,payer,count(*) as claims,
  sum(case when claim_status='DENIED' then 1 else 0 end) as denied,
  sum(charge_cents) as charge_cents,sum(paid_cents) as paid_cents,sum(balance_cents) as balance_cents
from {{ ref('claim_financials') }} group by service_month,payer
