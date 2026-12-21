-- Duplicate financial records

SELECT
    period_id,
    metric_id,
    statement_type,
    COUNT(*)

FROM financial_values

GROUP BY
    period_id,
    metric_id,
    statement_type

HAVING COUNT(*) > 1;


-- Missing financial values

SELECT
    COUNT(*)

FROM financial_values

WHERE value IS NULL;


-- Company-wise financial record count

SELECT
    c.ticker,
    COUNT(fv.id) AS total_records

FROM companies c

LEFT JOIN financial_periods fp
    ON fp.company_id = c.id

LEFT JOIN financial_values fv
    ON fv.period_id = fp.id

GROUP BY c.ticker

ORDER BY c.ticker;