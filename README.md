# Claims and Revenue Cycle Analytics

A reproducible portfolio implementation of the existing resume project; every record is fictional. The synthetic generator deliberately constructs 48,900 matchable and 1,100 unmatched payments, so 97.8% is a controlled test result, not a prediction or real healthcare accuracy improvement.

## Fast start (Windows, macOS, Linux)
1. Open `index.html` in Chrome or Edge. Select payer and month, reset filters, or export a filtered summary. No internet or installation is required for the supplied dashboard.
2. To reproduce from scratch, install Python 3.10+, open a terminal in this directory and run `python build.py` (Windows: `py build.py` also works). This executes the eight dbt model SQL files with SQLite in memory, checks record counts and accounting controls, then exports CSVs and rebuilds the dashboard.
3. To run a live local browser server, run `python serve.py`, open http://127.0.0.1:8000 and click **Refresh source data**. Ctrl+C stops the server. Local mode regenerates the deterministic sample.

## Full PostgreSQL + dbt Core implementation
Requires Python 3.10–3.12, Docker Desktop running, an internet connection for dependencies, and port 5432 free. Run the following in this directory:

```text
python -m venv .venv
```

Windows PowerShell: `.\.venv\Scripts\Activate.ps1` (or use `.venv\Scripts\python.exe -m pip ...` if activation is restricted). macOS/Linux: `source .venv/bin/activate`.

```text
python -m pip install -r requirements.txt
docker compose up -d --wait
python generate_data.py
dbt debug --profiles-dir .
dbt build --profiles-dir .
python build.py --postgres
python serve.py --postgres
```

Open http://127.0.0.1:8000. The PostgreSQL export queries the dbt views in schema `rcm`; click Refresh source data to re-query those views. After changing raw inputs, run `dbt seed --full-refresh --profiles-dir .` and `dbt build --profiles-dir .` before refreshing the browser. Stop with Ctrl+C and `docker compose down`. Password in compose/profiles is for local demo only; do not expose database to the internet. `dbt docs generate --profiles-dir .` and `dbt docs serve --profiles-dir .` produce lineage/docs locally.

## Architecture
Python generator → CSV seeds → PostgreSQL → dbt staging views → claim/payment reconciliation + claim financials → 4 reporting marts → browser dashboard / Power BI CSV import. The local fallback uses the same SQL transformations, without dbt's runtime. SQL files use `ref()` to establish dependencies. The quality gates are unique claim/payment IDs, valid statuses, 100,000 claim rows, 50,000 payment rows, 48,900 matched payments and billed = paid + outstanding.

## Data dictionary / grain
- `raw_claims`: one row per claim, fictional payer, service date, service day ordinal, snapshot day ordinal, charge in cents, status, denial category. PAID means a payment exists (possibly partial), not necessarily zero balance.
- `raw_payments`: one row per synthetic remittance; claim ID, payer, payment date, amount in cents. Unmatched payments have intentionally unknown IDs.
- `claim_financials`: one row per claim; matched amount and remaining outstanding balance; age in days from service date as of 2026-11-30. No write-offs, contractual allowances, real EDI or PHI.
- `payment_reconciliation`: one row per payment; matched via claim ID + payer; unmatched records remain in the exception dataset.
- Four aggregate exports: `rcm_summary`, `denial_summary`, `aging_summary`, `payment_summary`. Service month for claims and posting month for payments. Counts and cents are additive; ratios are calculated after filtering.

## Recruiter-accessible dashboard
Upload the generated `index.html` to the root of a new public GitHub repository and turn on Settings → Pages → Deploy from a branch → main / root. Only upload synthetic data and source code. The resulting GitHub Pages URL hosts the interactive snapshot, not a live database. Rebuild and push `index.html` after a refresh. Do not publish the local server or PostgreSQL port. Add the real URL to the resume only after testing it in a private browser window.

## Power BI
See `POWER_BI.md` for importing the exports, dimension relationships, DAX measures and dashboard assembly. A native PBIX is not included; create and save it using Power BI Desktop. Publishing/share permissions depend on the account.

## Verification
The SQLite build and browser dashboard were tested in the supplied environment. PostgreSQL/dbt execution and Power BI Desktop were not available there; run the full path above yourself before describing it as deployed or completed. The tests intentionally encode the generated dataset contract. If you change the number of records, update the contract and documentation accordingly.
