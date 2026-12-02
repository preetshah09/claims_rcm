with paid as (
  select claim_id, payer, sum(amount_cents) as paid_cents
  from {{ ref('payment_reconciliation') }} where match_status='Matched' group by claim_id,payer
), balances as (
  select c.*, coalesce(p.paid_cents,0) as paid_cents,
    case when c.charge_cents>coalesce(p.paid_cents,0) then c.charge_cents-coalesce(p.paid_cents,0) else 0 end as balance_cents
  from {{ ref('stg_claims') }} c left join paid p on c.claim_id=p.claim_id and c.payer=p.payer
)
select *, case when age_days<=30 then '0–30' when age_days<=60 then '31–60' when age_days<=90 then '61–90' else '90+' end as aging_bucket
from balances
