-- Retrieve features for a list of customerIDs
SELECT *
FROM churn_features
WHERE customerID IN ('ID123','ID456');