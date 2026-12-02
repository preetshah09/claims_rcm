"""Run SQLite preview with exact same model SQL, or export real dbt/Postgres output."""
import argparse,csv,json,re,sqlite3,os
from pathlib import Path
from generate_data import generate
ROOT=Path(__file__).resolve().parent
MODELS=['stg_claims','stg_payments','payment_reconciliation','claim_financials','rcm_summary','denial_summary','aging_summary','payment_summary']
EXPORTS=MODELS[-4:]
def sql(path): return re.sub(r"{{\s*ref\('([a-z_]+)'\)\s*}}",r'\1',path.read_text())
def local():
    generate(); c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
    for name in ['raw_claims','raw_payments']:
        with (ROOT/'seeds'/f'{name}.csv').open() as f:
            r=csv.reader(f); cols=next(r); types=['INTEGER' if x.endswith('_cents') or x.endswith('_day') else 'TEXT' for x in cols]
            c.execute(f'create table {name} ('+','.join(f'{k} {v}' for k,v in zip(cols,types))+')')
            c.executemany(f'insert into {name} values ('+','.join('?' for _ in cols)+')',r)
    for name in MODELS:
        c.execute(f'create table {name} as '+sql(ROOT/'models'/f'{name}.sql'))
    for test in (ROOT/'tests').glob('*.sql'):
        assert not c.execute(sql(test)).fetchall(),test.name
    for t,k in [('stg_claims','claim_id'),('stg_payments','payment_id'),('claim_financials','claim_id'),('payment_reconciliation','payment_id')]:
        assert c.execute(f'select count(*)=count(distinct {k}) from {t}').fetchone()[0]
    return c
def main():
    p=argparse.ArgumentParser();p.add_argument('--postgres',action='store_true');a=p.parse_args()
    if a.postgres:
        import psycopg
        from psycopg.rows import dict_row
        c=psycopg.connect(host=os.getenv('PGHOST','localhost'),dbname='portfolio',user='portfolio',password=os.getenv('PGPASSWORD','portfolio_local'),row_factory=dict_row)
        c.execute('set search_path to rcm')
    else: c=local()
    data={}
    for name in EXPORTS:
        rows=[dict(x) for x in c.execute(f'select * from {name} order by month,payer').fetchall()]
        # PostgreSQL sum(bigint) is Decimal; all exported metrics are integer cents/counts.
        rows=[{k:(v if isinstance(v,str) else int(v)) for k,v in r.items()} for r in rows]
        data[name]=rows
        path=ROOT/'exports'/f'{name}.csv';path.parent.mkdir(exist_ok=True)
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    html=(ROOT/'dashboard_template.html').read_text().replace('__DATA__',json.dumps(data)).replace('__ENGINE__','PostgreSQL + dbt' if a.postgres else 'SQLite preview of dbt SQL')
    (ROOT/'index.html').write_text(html,encoding='utf-8')
    print('PASS: dashboard and CSV exports created. Engine:', 'PostgreSQL' if a.postgres else 'SQLite')
    print('Claims:',sum(r['claims'] for r in data['rcm_summary']),'Payments:',sum(r['payments'] for r in data['payment_summary']),'Matched:',sum(r['matched'] for r in data['payment_summary']))
    c.close()
if __name__=='__main__': main()
