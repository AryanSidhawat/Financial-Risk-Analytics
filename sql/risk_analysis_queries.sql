SELECT * FROM loans_source LIMIT 3;
SELECT COUNT(*) AS total_loans,
       SUM(Exposure_Amount) AS total_exposure,
       ROUND(SUM(Outstanding_Balance), 2) AS total_outstanding
FROM loans_source;
SELECT COUNT(*) AS total_loans,
       SUM(Default_Flag) AS defaulted_loans,
       ROUND(100.0 * SUM(Default_Flag) / COUNT(*), 2) AS default_rate_pct
FROM loans_source;SELECT Credit_Rating,
       COUNT(*) AS loans,
       ROUND(SUM(Outstanding_Balance), 2) AS outstanding,
       SUM(Default_Flag) AS defaults
FROM loans_source
GROUP BY Credit_Rating
ORDER BY outstanding DESC;
SELECT Loan_ID, Product_Type, Credit_Rating, Outstanding_Balance
FROM loans_source
WHERE Payment_Status = 'Default'
ORDER BY Outstanding_Balance DESC
LIMIT 5;
-- Query 6: products whose default rate is above 5%
SELECT Product_Type,
       COUNT(*) AS loans,
       SUM(Default_Flag) AS defaults,
       ROUND(100.0 * SUM(Default_Flag) / COUNT(*), 2) AS default_rate_pct
FROM loans_source
GROUP BY Product_Type
HAVING default_rate_pct > 5
ORDER BY default_rate_pct DESC;
-- Query 7: loans grouped into days-past-due buckets
SELECT CASE WHEN Days_Past_Due = 0 THEN 'Current'
            WHEN Days_Past_Due < 30 THEN '1-29 days'
            WHEN Days_Past_Due < 60 THEN '30-59 days'
            WHEN Days_Past_Due < 90 THEN '60-89 days'
            ELSE '90+ days (default)' END AS dpd_bucket,
       COUNT(*) AS loans,
       ROUND(SUM(Outstanding_Balance), 2) AS outstanding
FROM loans_source
GROUP BY dpd_bucket
ORDER BY MIN(Days_Past_Due);
-- Query 8: balance and defaults by customer type (loans joined to customers)
SELECT c.Customer_Type,
       COUNT(*) AS loans,
       ROUND(SUM(l.Outstanding_Balance), 2) AS outstanding,
       SUM(l.Default_Flag) AS defaults
FROM loans_source l
JOIN customers c ON l.Customer_ID = c.Customer_ID
GROUP BY c.Customer_Type
ORDER BY outstanding DESC;
-- Query 9: total Expected Credit Loss = PD x LGD x EAD (defaulted loans use PD = 1)
SELECT ROUND(SUM(CASE WHEN l.Default_Flag = 1 THEN 1.0 ELSE p.Value END
                 * g.Value * l.Outstanding_Balance), 2) AS total_ecl
FROM loans_source l
JOIN assumptions p ON p.Parameter = 'PD'  AND p.Key = l.Credit_Rating
JOIN assumptions g ON g.Parameter = 'LGD' AND g.Key = l.Product_Type;
-- Query 10: ECL by product type
SELECT l.Product_Type,
       COUNT(*) AS loans,
       ROUND(SUM(l.Outstanding_Balance), 2) AS ead,
       ROUND(SUM(CASE WHEN l.Default_Flag = 1 THEN 1.0 ELSE p.Value END
                 * g.Value * l.Outstanding_Balance), 2) AS ecl
FROM loans_source l
JOIN assumptions p ON p.Parameter = 'PD'  AND p.Key = l.Credit_Rating
JOIN assumptions g ON g.Parameter = 'LGD' AND g.Key = l.Product_Type
GROUP BY l.Product_Type
ORDER BY ecl DESC;
-- Query 11: how many Loan_IDs appear more than once in the reporting extract
SELECT COUNT(*) AS duplicated_loan_ids
FROM (SELECT Loan_ID
      FROM loans_reporting
      GROUP BY Loan_ID
      HAVING COUNT(*) > 1);
	  -- Query 12: loans in source that are missing from reporting
SELECT s.Loan_ID, s.Product_Type, s.Outstanding_Balance
FROM loans_source s
LEFT JOIN loans_reporting r ON s.Loan_ID = r.Loan_ID
WHERE r.Loan_ID IS NULL
ORDER BY s.Outstanding_Balance DESC;
-- Query 13: loans in reporting that do not exist in source (duplicates removed first)
SELECT r.Loan_ID, r.Outstanding_Balance
FROM (SELECT DISTINCT * FROM loans_reporting) r
LEFT JOIN loans_source s ON r.Loan_ID = s.Loan_ID
WHERE s.Loan_ID IS NULL
ORDER BY r.Loan_ID;
-- Query 14: loans where the reporting balance differs from source by 1.00 or more
SELECT s.Loan_ID,
       s.Outstanding_Balance AS source_balance,
       r.Outstanding_Balance AS reporting_balance,
       ROUND(r.Outstanding_Balance - s.Outstanding_Balance, 2) AS variance
FROM loans_source s
JOIN (SELECT DISTINCT * FROM loans_reporting) r ON s.Loan_ID = r.Loan_ID
WHERE ABS(r.Outstanding_Balance - s.Outstanding_Balance) >= 1
ORDER BY ABS(r.Outstanding_Balance - s.Outstanding_Balance) DESC
LIMIT 5;
-- Query 14b: number of balance breaks and their net amount
SELECT COUNT(*) AS balance_breaks,
       ROUND(SUM(r.Outstanding_Balance - s.Outstanding_Balance), 2) AS net_break_amount
FROM loans_source s
JOIN (SELECT DISTINCT * FROM loans_reporting) r ON s.Loan_ID = r.Loan_ID
WHERE ABS(r.Outstanding_Balance - s.Outstanding_Balance) >= 1;
-- Query 15: net variance = reporting total (duplicates removed) minus source total
SELECT ROUND(
         (SELECT SUM(Outstanding_Balance) FROM (SELECT DISTINCT * FROM loans_reporting))
       - (SELECT SUM(Outstanding_Balance) FROM loans_source), 2) AS net_variance;
	   -- Query 16: High severity issues that are not yet resolved
SELECT Issue_ID, Category, Reference, Severity, Owner, Status, Target_Date
FROM issue_log
WHERE Severity = 'High' AND Status <> 'Resolved'
ORDER BY Target_Date, Issue_ID;