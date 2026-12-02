select payment_month as month,payer,count(*) as payments,
  sum(case when match_status='Matched' then 1 else 0 end) as matched,
  sum(case when match_status='Unmatched' then 1 else 0 end) as unmatched,
  sum(case when match_status='Unmatched' then amount_cents else 0 end) as exception_cents
from {{ ref('payment_reconciliation') }} group by payment_month,payer
