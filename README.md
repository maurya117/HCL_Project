# Personal Expense Tracker and Budget Dashboard

## Run
1. `pip install pandas matplotlib`
2. `python python/generate_data.py` then `python python/clean.py`
3. In Oracle (SQL Developer or SQL*Plus, empty schema) run in order: `sql/01_ddl.sql`, `02_load.sql`, `03_views_queries.sql`, `04_budget_check.sql`
4. Build the dashboard with `powerbi/BUILD_GUIDE.md`

## Folders
`data/` raw, clean, budget, rejected and expected results. `python/` scripts. `sql/` Oracle scripts. `docs/` report, data-quality report, insights, chart preview.

## Browser dashboard
Open `dashboard.html` (works offline). It is an HTML stand-in, not a Power BI file.

## Testing
Query and budget logic was tested with a SQLite emulation. The PL/SQL procedure has not been run in Oracle.

From the project folder, after clean.py: `python python/build_dashboard.py` and `python python/test_logic.py`.
