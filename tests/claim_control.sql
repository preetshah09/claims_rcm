select count(*) as failure from {{ ref('claim_financials') }}
having count(*) <> 100000 or min(balance_cents) < 0 or sum(charge_cents) <> sum(paid_cents)+sum(balance_cents)
