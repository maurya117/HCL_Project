CREATE TABLE dim_category (category_id NUMBER PRIMARY KEY, category_name VARCHAR2(30) NOT NULL UNIQUE);
CREATE TABLE dim_payment_mode (mode_id NUMBER PRIMARY KEY, mode_name VARCHAR2(20) NOT NULL UNIQUE);
CREATE TABLE dim_date (date_key DATE PRIMARY KEY, yr NUMBER(4), month_no NUMBER(2), year_month CHAR(7));
CREATE TABLE budget (category_id NUMBER PRIMARY KEY REFERENCES dim_category,
  monthly_limit NUMBER(10,2) NOT NULL CHECK (monthly_limit > 0));
CREATE TABLE fact_expense (txn_id VARCHAR2(10) PRIMARY KEY,
  date_key DATE NOT NULL REFERENCES dim_date,
  category_id NUMBER NOT NULL REFERENCES dim_category,
  mode_id NUMBER NOT NULL REFERENCES dim_payment_mode,
  description VARCHAR2(100), amount NUMBER(10,2) NOT NULL,
  is_refund NUMBER(1) CHECK (is_refund IN (0,1)));
CREATE TABLE budget_alert (year_month CHAR(7), category_id NUMBER REFERENCES dim_category,
  spent NUMBER(10,2), monthly_limit NUMBER(10,2), over_by NUMBER(10,2),
  PRIMARY KEY (year_month, category_id));
