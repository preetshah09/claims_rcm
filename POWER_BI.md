# Power BI implementation guide

1. Open Power BI Desktop → Get data → Text/CSV, import all four files in `exports/`. Rename queries to `rcm_summary`, `payment_summary`, `denial_summary`, `aging_summary` if necessary. Keep count/cents fields as Whole Number and month/payer/category as Text.
2. Modeling → New table:

```DAX
DimMonth = DISTINCT(UNION(SELECTCOLUMNS(rcm_summary,"month",rcm_summary[month]), SELECTCOLUMNS(payment_summary,"month",payment_summary[month])))
DimPayer = DISTINCT(UNION(SELECTCOLUMNS(rcm_summary,"payer",rcm_summary[payer]),SELECTCOLUMNS(payment_summary,"payer",payment_summary[payer])))
```

3. Create one-to-many single-direction relationships from both dimensions to their respective columns in each of the four tables. Do not connect facts directly. Use DimMonth and DimPayer for slicers. Date meanings differ: service month versus payment posting month.
4. Create measures individually:

```DAX
Total Claims = SUM(rcm_summary[claims])
Denied Claims = SUM(rcm_summary[denied])
Denial Rate = DIVIDE([Denied Claims], [Total Claims])
Billed Amount = DIVIDE(SUM(rcm_summary[charge_cents]),100)
Outstanding AR = DIVIDE(SUM(rcm_summary[balance_cents]),100)
Total Payments = SUM(payment_summary[payments])
Matched Payments = SUM(payment_summary[matched])
Match Rate = DIVIDE([Matched Payments],[Total Payments])
Unmatched Payments = SUM(payment_summary[unmatched])
Unmatched Amount = DIVIDE(SUM(payment_summary[exception_cents]),100)
Aging Balance = DIVIDE(SUM(aging_summary[balance_cents]),100)
Denial Count by Reason = SUM(denial_summary[denied])
```

5. Format rates as percentages and amounts as USD currency. Add cards for total claims, denial rate, outstanding AR, payments, match rate, unmatched payments. Add line chart (DimMonth[month], Total Claims), bar charts (denial_summary[category], Denial Count by Reason; aging_summary[category], Aging Balance), payer bar chart (DimPayer[payer], Unmatched Payments), and payer matrix containing claims, denial rate, billed, AR, match rate. Sort month ascending. Save as `Claims_RCM.pbix`.
6. Check all filters reset: 100,000 claims, 50,000 payments, 48,900 matched, 1,100 unmatched, 97.8% match rate. Refresh after rebuilding the CSV exports. The match rate measures key matches, not correctness of payments; synthetic A/R excludes contractual adjustments.
7. Optional: use Get Data → PostgreSQL database → localhost, portfolio, and import the four `rcm` views instead of CSV. A published service dataset accessing localhost needs a configured gateway; do not expose local credentials. The browser demo is separate and works without Power BI.
