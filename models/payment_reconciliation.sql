select p.*, case when c.claim_id is null then 'Unmatched' else 'Matched' end as match_status
from {{ ref('stg_payments') }} p
left join {{ ref('stg_claims') }} c on p.claim_id=c.claim_id and p.payer=c.payer
