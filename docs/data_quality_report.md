# Data quality report

| Check | Result | Action |
|---|---|---|
| Raw rows | 528 | |
| Exact duplicate rows | 4 | Removed |
| Missing amount or invalid date | 2 | Moved to rejected_rows.csv |
| Clean rows | 522 | |
| Blank category | 54 | Filled by keyword rules, else Uncategorised |
| Uncategorised after rules | 24 | Kept and reported |
| Refunds (negative amounts) | 6 | Kept, netted against spend |
| Dates in DD/MM/YYYY | 11 | Converted to ISO |
| Month-end entries | 33 | Kept in their own month |
| Monthly totals vs raw file | Match for all 12 months | Independent plain-Python check |
