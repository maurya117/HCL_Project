# Power BI build guide

1. Get data > Text/CSV: load `expenses_clean.csv` (name it Expenses) and `budget.csv` (name it Budget). Set txn_date to Date.
2. Modeling > New table:
   `Calendar = ADDCOLUMNS(CALENDAR(DATE(2025,1,1),DATE(2025,12,31)),"Month",FORMAT([Date],"yyyy-MM"))`
3. Relationships: Calendar[Date] 1:* Expenses[txn_date]; Budget[category] 1:* Expenses[category].
4. Measures (create one at a time):

```DAX
Net Spend = SUM(Expenses[amount])
Gross Spend = CALCULATE([Net Spend], Expenses[amount] > 0)
Refunds = -CALCULATE([Net Spend], Expenses[amount] < 0)
Avg Monthly Spend = AVERAGEX(VALUES(Calendar[Month]), [Net Spend])
Total Budget = SUM(Budget[monthly_limit]) * DISTINCTCOUNT(Calendar[Month])
Budget Variance = [Total Budget] - [Net Spend]
Breach Count =
COUNTROWS(FILTER(
    CROSSJOIN(VALUES(Calendar[Month]), VALUES(Budget[category])),
    [Net Spend] > CALCULATE(SUM(Budget[monthly_limit]))))
```

5. Page "Overview": cards for Net Spend, Avg Monthly Spend, Refunds, Budget Variance, Breach Count; pie (Budget[category], Net Spend); line (Calendar[Date] hierarchy, Net Spend) with a trend line from the Analytics pane; slicers for Calendar[Month], Budget[category], Expenses[payment_mode].
6. Page "Budget": matrix (rows Budget[category], columns Calendar[Month], values Net Spend); add conditional formatting by hand against each limit, or show Breach Count beside it.
7. Drill-down: on the line chart, turn on drill mode (Quarter > Month > Day).
8. Check: unfiltered Net Spend and each month must equal `monthly_totals.csv`. Breach Count must equal the row count of `expected_breaches.csv`. Note that the payment mode slicer changes breach results, so clear it for this check.
9. Save as `Expense_Dashboard.pbix`.
