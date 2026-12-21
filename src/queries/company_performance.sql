SELECT
    c.ticker,
    c.company_name,
    fp.financial_year,
    fm.metric_code,
    fv.value,
    fv.unit

FROM financial_values fv

JOIN financial_metrics fm
    ON fm.id = fv.metric_id

JOIN financial_periods fp
    ON fp.id = fv.period_id

JOIN companies c
    ON c.id = fp.company_id

WHERE c.ticker = 'TCS'
  AND fp.reporting_scope = 'consolidated'

ORDER BY
    fp.financial_year,
    fm.metric_code;