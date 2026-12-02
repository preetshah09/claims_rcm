"""Reproducible synthetic data only. No PHI or real payer data."""
import csv, random
from pathlib import Path
from datetime import date, timedelta
ROOT=Path(__file__).resolve().parent
AS_OF=date(2026,11,30)
PAYERS=[f'Payer {x}' for x in 'ABCDEF']
REASONS=['Eligibility','Authorization','Coding','Duplicate','Timely filing','Medical necessity','Missing information','Other']
def generate():
    rng=random.Random(42); out=ROOT/'seeds'; out.mkdir(exist_ok=True)
    matched=set(rng.sample(range(1,100001),48900)); claims={}
    with (out/'raw_claims.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['claim_id','payer','service_date','service_day','as_of_day','charge_cents','claim_status','denial_reason'])
        for i in range(1,100001):
            payer=rng.choice(PAYERS); d=AS_OF-timedelta(days=rng.randrange(1,365)); charge=rng.randrange(5000,250001)
            status='PAID' if i in matched else ('DENIED' if rng.random()<.28 else 'OPEN')
            reason=rng.choice(REASONS) if status=='DENIED' else 'None'
            claims[i]=(payer,d,charge);w.writerow([f'C{i:06}',payer,d.isoformat(),d.toordinal(),AS_OF.toordinal(),charge,status,reason])
    with (out/'raw_payments.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['payment_id','claim_id','payer','payment_date','amount_cents'])
        for j,i in enumerate(sorted(matched),1):
            payer,d,charge=claims[i]; w.writerow([f'P{j:06}',f'C{i:06}',payer,min(AS_OF,d+timedelta(days=rng.randrange(1,45))).isoformat(),int(charge*rng.uniform(.65,1))])
        for j in range(48901,50001):
            d=AS_OF-timedelta(days=rng.randrange(0,365));w.writerow([f'P{j:06}',f'UNKNOWN{j}',rng.choice(PAYERS),d.isoformat(),rng.randrange(1000,150000)])
    print('Generated 100,000 claims and 50,000 payments (synthetic).')
if __name__=='__main__': generate()
