SELECT
    c.ticker,
    fp.financial_year,

    MAX(
        CASE
            WHEN fm.metric_code = 'revenue_from_operations'
            THEN fv.value
        END
    ) AS revenue,

    MAX(
        CASE
            WHEN fm.metric_code = 'profit_for_the_year'
            THEN fv.value
        END
    ) AS net_profit,

    MAX(
        CASE
            WHEN fm.metric_code = 'total_assets'
            THEN fv.value
        END
    ) AS total_assets

FROM financial_values fv

JOIN financial_metrics fm
    ON fm.id = fv.metric_id

JOIN financial_periods fp
    ON fp.id = fv.period_id

JOIN companies c
    ON c.id = fp.company_id

WHERE fp.reporting_scope = 'consolidated'

GROUP BY
    c.ticker,
    fp.financial_year

ORDER BY
    c.ticker,
    fp.financial_year;