select count(*) as failure from {{ ref('payment_reconciliation') }}
having count(*) <> 50000 or sum(case when match_status='Matched' then 1 else 0 end) <> 48900
