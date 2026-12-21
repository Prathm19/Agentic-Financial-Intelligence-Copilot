from sqlalchemy import text
from src.database.connection import engine

def fetch_financial_values(ticker: str | None, financial_years: list[str] | None = None) -> dict:
    if not ticker:
        return {"status": "needs_company", "records": [], "message": "Please specify a company ticker, such as TCS."}

    years = financial_years or []
    sql = text("""
        SELECT
            c.ticker,
            c.company_name,
            fp.financial_year,
            fp.reporting_scope,
            fp.currency,
            fm.metric_code,
            fm.metric_name,
            fv.value,
            fv.unit,
            fv.statement_type,
            fv.reporting_basis,
            fv.source_file,
            fv.source_page,
            fv.extraction_method
        FROM financial_values fv
        JOIN financial_periods fp ON fp.id = fv.period_id
        JOIN companies c ON c.id = fp.company_id
        JOIN financial_metrics fm ON fm.id = fv.metric_id
        WHERE UPPER(c.ticker) = :ticker
          AND fp.reporting_scope = 'consolidated'
          AND (:has_years = FALSE OR fp.financial_year = ANY(:years))
        ORDER BY fp.financial_year, fm.metric_code
    """)

    # This connection is explicitly read-only for the duration of the transaction.
    with engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
        rows = conn.execute(sql, {
            "ticker": ticker.upper(),
            "has_years": bool(years),
            "years": years
        }).mappings().all()

    records = [dict(row) for row in rows]
    return {
        "status": "success" if records else "no_data",
        "records": records,
        "record_count": len(records),
        "message": None if records else f"No consolidated financial records found for {ticker.upper()} in the requested period(s)."
    }
