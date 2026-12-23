"""Clean, categorise and reconcile expenses; writes CSVs and the Oracle load script."""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; D = ROOT/"data"
RULES = {"Food":["swiggy","zomato","cafe"], "Groceries":["bigbasket","dmart","kirana"],
 "Transport":["uber","metro","petrol"], "Utilities":["electricity","jio","broadband"],
 "Shopping":["amazon","flipkart","myntra"], "Entertainment":["netflix","bookmyshow","spotify"],
 "Health":["apollo","clinic"], "Rent":["rent"]}
BUDGET = {"Food":5000,"Groceries":5500,"Transport":3800,"Utilities":3500,"Shopping":5000,
 "Entertainment":1500,"Health":1000,"Rent":12000,"Uncategorised":1500}

raw = pd.read_csv(D/"expenses_raw.csv", dtype=str, keep_default_na=False)
dup = raw.duplicated()
df = raw[~dup].copy()
iso = pd.to_datetime(df.txn_date, format="%Y-%m-%d", errors="coerce")
dmy = pd.to_datetime(df.txn_date, format="%d/%m/%Y", errors="coerce")
df["date"] = iso.fillna(dmy)
df["amt"] = pd.to_numeric(df.amount, errors="coerce")
bad = df.date.isna() | df.amt.isna()
df[bad][raw.columns].to_csv(D/"rejected_rows.csv", index=False)
df = df[~bad].copy()

def categorise(r):
    if r.category.strip(): return r.category.strip()
    for cat, keys in RULES.items():
        if any(k in r.description.lower() for k in keys): return cat
    return "Uncategorised"
blank = int((df.category.str.strip()=="").sum())
df["category"] = df.apply(categorise, axis=1)
df["is_refund"] = (df.amt < 0).astype(int)
clean = pd.DataFrame({"txn_id":df.txn_id, "txn_date":df.date.dt.strftime("%Y-%m-%d"),
  "description":df.description, "category":df.category, "amount":df.amt.astype(int),
  "payment_mode":df.payment_mode, "is_refund":df.is_refund})
clean.to_csv(D/"expenses_clean.csv", index=False)
pd.DataFrame(BUDGET.items(), columns=["category","monthly_limit"]).to_csv(D/"budget.csv", index=False)

clean["month"] = clean.txn_date.str[:7]
monthly = clean.groupby("month").amount.sum()
monthly.rename("net_spend").to_csv(D/"monthly_totals.csv")

# Independent reconciliation: plain Python on the raw file, no pandas logic reused
import csv, datetime as dt
seen, check = set(), {}
for r in csv.reader(open(D/"expenses_raw.csv")):
    if r[0]=="txn_id" or tuple(r) in seen: continue
    seen.add(tuple(r))
    for f in ("%Y-%m-%d","%d/%m/%Y"):
        try: d = dt.datetime.strptime(r[1], f); break
        except ValueError: d = None
    if d and r[4]:
        k = d.strftime("%Y-%m"); check[k] = check.get(k,0)+int(r[4])
assert check == monthly.to_dict(), "Monthly totals do not reconcile"

spend = clean.groupby(["month","category"]).amount.sum().reset_index()
spend["limit"] = spend.category.map(BUDGET)
breach = spend[spend.amount > spend["limit"]]
breach.to_csv(D/"expected_breaches.csv", index=False)

q = lambda s: "'" + s.replace("'", "''") + "'"
cats = list(BUDGET); modes = sorted(clean.payment_mode.unique())
L = ["SET DEFINE OFF;"]
for i,c in enumerate(cats,1):
    L += [f"INSERT INTO dim_category VALUES ({i}, {q(c)});", f"INSERT INTO budget VALUES ({i}, {BUDGET[c]});"]
L += [f"INSERT INTO dim_payment_mode VALUES ({i}, {q(m)});" for i,m in enumerate(modes,1)]
L.append("""INSERT INTO dim_date
SELECT d, EXTRACT(YEAR FROM d), EXTRACT(MONTH FROM d), TO_CHAR(d,'YYYY-MM')
FROM (SELECT DATE '2025-01-01' + LEVEL - 1 AS d FROM dual CONNECT BY LEVEL <= 365);""")
L += [f"INSERT INTO fact_expense VALUES ({q(r.txn_id)}, DATE '{r.txn_date}', {cats.index(r.category)+1}, "
      f"{modes.index(r.payment_mode)+1}, {q(r.description)}, {r.amount}, {r.is_refund});" for r in clean.itertuples()]
L.append("COMMIT;")
(ROOT/"sql/02_load.sql").write_text("\n".join(L)+"\n")

top = clean.groupby("category").amount.sum().sort_values(ascending=False)
total = int(clean.amount.sum())
(ROOT/"docs/data_quality_report.md").write_text(f"""# Data quality report

| Check | Result | Action |
|---|---|---|
| Raw rows | {len(raw)} | |
| Exact duplicate rows | {int(dup.sum())} | Removed |
| Missing amount or invalid date | {int(bad.sum())} | Moved to rejected_rows.csv |
| Clean rows | {len(clean)} | |
| Blank category | {blank} | Filled by keyword rules, else Uncategorised |
| Uncategorised after rules | {int((clean.category=='Uncategorised').sum())} | Kept and reported |
| Refunds (negative amounts) | {int(clean.is_refund.sum())} | Kept, netted against spend |
| Dates in DD/MM/YYYY | {int(dmy[~dup].notna().sum())} | Converted to ISO |
| Month-end entries | {int(pd.to_datetime(clean.txn_date).dt.is_month_end.sum())} | Kept in their own month |
| Monthly totals vs raw file | Match for all {len(monthly)} months | Independent plain-Python check |
""")
(ROOT/"docs/insights.md").write_text(f"""# Insights summary (synthetic data, 2025)

- Net spend was Rs {total:,}, an average of Rs {total/12:,.0f} per month.
- {top.index[0]} was the largest category at Rs {top.iloc[0]:,} ({top.iloc[0]/total:.0%}), followed by {top.index[1]} at Rs {top.iloc[1]:,}.
- The highest month was {monthly.idxmax()} (Rs {monthly.max():,}) and the lowest was {monthly.idxmin()} (Rs {monthly.min():,}).
- There were {len(breach)} category-month budget breaches. {breach.category.value_counts().index[0]} breached most often ({breach.category.value_counts().iloc[0]} months).
- Suggested action: review the most frequently breached category and either cut spend or set a more realistic limit.
""")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig,(a,b) = plt.subplots(1,2,figsize=(13,5))
a.pie(top, labels=top.index, autopct="%1.0f%%"); a.set_title("Spend by category")
b.plot(monthly.index.str[5:], monthly.values, marker="o"); b.set_title("Monthly net spend (Rs), 2025"); b.set_ylim(0)
plt.tight_layout(); plt.savefig(ROOT/"docs/python_preview.png", dpi=130)
print(len(raw), len(clean), total, len(breach)); print((ROOT/"docs/insights.md").read_text())
