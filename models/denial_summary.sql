select service_month as month,payer,denial_reason as category,count(*) as denied
from {{ ref('claim_financials') }} where claim_status='DENIED' group by service_month,payer,denial_reason
