# SQLite emulation of the Oracle scripts (dialect differences translated)
import sqlite3, re, csv
db=sqlite3.connect(":memory:"); db.execute("PRAGMA foreign_keys=ON")
db.executescript(open("sql/01_ddl.sql").read().replace("REFERENCES dim_category","REFERENCES dim_category(category_id)").replace("REFERENCES dim_date","REFERENCES dim_date(date_key)").replace("REFERENCES dim_payment_mode","REFERENCES dim_payment_mode(mode_id)"))
db.execute("""WITH RECURSIVE c(d) AS (SELECT '2025-01-01' UNION ALL SELECT date(d,'+1 day') FROM c WHERE d<'2025-12-31')
 INSERT INTO dim_date SELECT d,2025,CAST(substr(d,6,2) AS INT),substr(d,1,7) FROM c""")
for line in open("sql/02_load.sql"):
    if line.startswith("INSERT INTO") and " VALUES " in line: db.execute(line.replace("DATE '","'"))
v=open("sql/03_views_queries.sql").read().replace("CREATE OR REPLACE VIEW","CREATE VIEW")
for s in v.split(";"):
    if s.strip(): db.execute(s).fetchall()
m=dict(db.execute("SELECT * FROM v_monthly_spend"))
assert m=={r['month']:int(r['net_spend']) for r in csv.DictReader(open("data/monthly_totals.csv"))}
b={(r[0],r[1]) for r in db.execute("SELECT year_month,category_name FROM v_category_month WHERE spent>monthly_limit")}
assert b=={(r['month'],r['category']) for r in csv.DictReader(open("data/expected_breaches.csv"))}
print("rows",db.execute("SELECT COUNT(*) FROM fact_expense").fetchone()[0],"months",len(m),"breaches",len(b),"ALL PASS")
