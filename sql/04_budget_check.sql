CREATE OR REPLACE PROCEDURE check_budget(p_month IN VARCHAR2 DEFAULT NULL) IS
  v_count NUMBER := 0;
BEGIN
  DELETE FROM budget_alert WHERE p_month IS NULL OR year_month = p_month;
  FOR r IN (SELECT * FROM v_category_month
            WHERE (p_month IS NULL OR year_month = p_month) AND spent > monthly_limit
            ORDER BY year_month, category_name) LOOP
    INSERT INTO budget_alert
    VALUES (r.year_month, r.category_id, r.spent, r.monthly_limit, r.spent - r.monthly_limit);
    DBMS_OUTPUT.PUT_LINE(r.year_month || ' ' || r.category_name || ' over by ' || (r.spent - r.monthly_limit));
    v_count := v_count + 1;
  END LOOP;
  DBMS_OUTPUT.PUT_LINE('Breaches: ' || v_count);
  COMMIT;
END;
/
SET SERVEROUTPUT ON;
EXEC check_budget;
