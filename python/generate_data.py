"""Create the synthetic raw expense CSV (fixed seed, so it is reproducible)."""
import csv, random, datetime as dt, calendar
from pathlib import Path
random.seed(9)
ROOT = Path(__file__).resolve().parents[1]
CATS = {  # category: (merchants, low, high, entries per month)
 "Food": (["Swiggy order","Zomato order","Cafe Coffee Day"],120,600,14),
 "Groceries": (["BigBasket","DMart","Kirana store"],200,1500,6),
 "Transport": (["Uber ride","Metro recharge","Petrol pump"],100,700,9),
 "Utilities": (["Electricity bill","Jio recharge","Broadband bill"],300,1800,3),
 "Shopping": (["Amazon","Flipkart","Myntra"],300,3000,3),
 "Entertainment": (["Netflix","BookMyShow","Spotify"],150,800,3),
 "Health": (["Apollo Pharmacy","Clinic visit"],150,1200,1),
 "Unknown": (["UPI transfer","Misc payment"],50,900,2)}
rows = []
def add(d, desc, cat, amt):
    rows.append([d, desc, cat, amt, random.choice(["UPI","Card","Cash","Net Banking"])])
for m in range(1, 13):
    last = calendar.monthrange(2025, m)[1]
    add(dt.date(2025,m,1), "House rent", "Rent", 12000)
    for cat,(names,lo,hi,n) in CATS.items():
        for _ in range(n):
            add(dt.date(2025,m,random.randint(1,last)), random.choice(names),
                "" if cat=="Unknown" or random.random()<0.06 else cat, random.randint(lo,hi))
    add(dt.date(2025,m,last), "DMart", "Groceries", random.randint(200,900))  # month end
    if m % 2 == 0:
        add(dt.date(2025,m,random.randint(5,25)), "Amazon refund", "Shopping", -random.randint(200,900))
rows.sort(key=lambda r: r[0])
out = [[f"T{i:04d}", r[0].isoformat()] + r[1:] for i, r in enumerate(rows, 1)]
for i in range(10, len(out), 47):          # alternative date format
    y,m,d = out[i][1].split("-"); out[i][1] = f"{d}/{m}/{y}"
out += [list(out[i]) for i in (5,90,200,333)]   # duplicate rows
out += [["T9001","2025-03-14","Uber ride","Transport","","UPI"],
        ["T9002","2025-02-30","BigBasket","Groceries",450,"Card"]]
with open(ROOT/"data/expenses_raw.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["txn_id","txn_date","description","category","amount","payment_mode"]); w.writerows(out)
