from sqlalchemy import text

from src.database.connection import engine

from src.analytics.financial_calculator import (
    calculate_kpis
)


def get_company_financials(ticker, financial_year):

    query = text("""
        SELECT
            fm.metric_code,
            fv.value

        FROM financial_values fv

        JOIN financial_metrics fm
            ON fm.id = fv.metric_id

        JOIN financial_periods fp
            ON fp.id = fv.period_id

        JOIN companies c
            ON c.id = fp.company_id

        WHERE c.ticker = :ticker
          AND fp.financial_year = :financial_year
          AND fp.reporting_scope = 'consolidated'
    """)

    with engine.connect() as connection:

        rows = connection.execute(
            query,
            {
                "ticker": ticker,
                "financial_year": financial_year
            }
        ).fetchall()

    return {
        row.metric_code: float(row.value)
        for row in rows
    }


def analyze_company(ticker, financial_year):

    financials = get_company_financials(
        ticker,
        financial_year
    )

    if not financials:
        raise ValueError("No financial data found.")

    kpis = calculate_kpis(financials)

    print("\nFINANCIAL ANALYSIS")

    print("Company:", ticker)

    print("Financial year:", financial_year)

    print("\nFinancial KPIs:")

    for name, value in kpis.items():

        print(
            f"{name}: {value if value is not None else 'Not available'}"
        )

    return kpis


if __name__ == "__main__":

    analyze_company("TCS", "FY2024-25")
