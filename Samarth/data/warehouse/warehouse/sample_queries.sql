-- Example queries
SELECT COUNT(*) AS n_rows FROM transformed_telco;
SELECT Churn, AVG(MonthlyCharges) AS avg_monthly FROM transformed_telco GROUP BY Churn;
SELECT Contract, COUNT(*) AS n FROM transformed_telco GROUP BY Contract ORDER BY n DESC;