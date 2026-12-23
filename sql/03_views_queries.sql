CREATE OR REPLACE VIEW v_monthly_spend AS
SELECT d.year_month, SUM(f.amount) AS net_spend
FROM fact_expense f JOIN dim_date d ON d.date_key = f.date_key
GROUP BY d.year_month;

CREATE OR REPLACE VIEW v_category_month AS
SELECT d.year_month, c.category_id, c.category_name, SUM(f.amount) AS spent, b.monthly_limit
FROM fact_expense f
JOIN dim_date d ON d.date_key = f.date_key
JOIN dim_category c ON c.category_id = f.category_id
JOIN budget b ON b.category_id = c.category_id
GROUP BY d.year_month, c.category_id, c.category_name, b.monthly_limit;

-- Month-on-month change and running total
SELECT year_month, net_spend,
       net_spend - LAG(net_spend) OVER (ORDER BY year_month) AS change_vs_prev,
       SUM(net_spend) OVER (ORDER BY year_month) AS running_total
FROM v_monthly_spend ORDER BY year_month;

-- Top 3 categories in each month
SELECT * FROM (
  SELECT year_month, category_name, spent,
         RANK() OVER (PARTITION BY year_month ORDER BY spent DESC) AS rnk
  FROM v_category_month)
WHERE rnk <= 3 ORDER BY year_month, rnk;

-- Uncategorised and refund entries
SELECT f.* FROM fact_expense f JOIN dim_category c ON c.category_id = f.category_id
WHERE c.category_name = 'Uncategorised' OR f.is_refund = 1 ORDER BY f.date_key;
