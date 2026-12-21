import pandas as pd

from decimal import Decimal, InvalidOperation
from datetime import datetime

from sqlalchemy import text

from src.database.connection import engine


CSV_PATH = (
    "data/processed/validated/"
    "postgres_ready_financial_data.csv"
)


def get_reporting_scope(reporting_basis):

    basis = str(reporting_basis).lower()

    if "consolidated" in basis:
        return "consolidated"

    if "standalone" in basis:
        return "standalone"

    return "unknown"


def parse_value(value):

    try:

        cleaned = str(value).replace(",", "").strip()

        return Decimal(cleaned)

    except (InvalidOperation, ValueError):

        raise ValueError(f"Invalid financial value: {value}")


def get_category(metric):

    metric = metric.lower()

    if any(x in metric for x in [
        "revenue", "income", "profit", "expense", "tax"
    ]):
        return "income_statement"

    if any(x in metric for x in [
        "asset", "liabilit", "equity", "cash",
        "receivable", "payable", "borrow"
    ]):
        return "balance_sheet"

    if any(x in metric for x in [
        "operating", "investing", "financing",
        "cash_flow"
    ]):
        return "cash_flow"

    if any(x in metric for x in [
        "deposit", "advance", "npa", "casa",
        "interest", "capital_adequacy"
    ]):
        return "banking"

    return "other"


def parse_financial_year(financial_year):

    start_year = int(financial_year[2:6])

    start_date = datetime(start_year, 4, 1).date()

    end_date = datetime(start_year + 1, 3, 31).date()

    return start_date, end_date


def load_data():

    df = pd.read_csv(CSV_PATH)

    required_columns = [
        "ticker",
        "financial_year",
        "statement_type",
        "metric",
        "value",
        "unit"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing CSV columns: {missing}"
        )

    inserted = 0
    updated = 0

    with engine.begin() as connection:

        run_id = connection.execute(
            text("""
                INSERT INTO ingestion_runs (
                    source_file,
                    total_records,
                    status
                )
                VALUES (
                    :source_file,
                    :total_records,
                    'running'
                )
                RETURNING id
            """),
            {
                "source_file": CSV_PATH,
                "total_records": len(df)
            }
        ).scalar_one()

        try:

            for _, row in df.iterrows():

                ticker = str(row["ticker"]).strip()

                company = connection.execute(
                    text("""
                        SELECT id
                        FROM companies
                        WHERE ticker = :ticker
                    """),
                    {"ticker": ticker}
                ).fetchone()

                if company is None:

                    raise ValueError(
                        f"Company not found: {ticker}"
                    )

                company_id = company[0]

                fiscal_year = str(row["financial_year"])

                basis = get_reporting_scope(
                    row.get("reporting_basis", "")
                )

                start_date, end_date = (
                    parse_financial_year(fiscal_year)
                )

                period_id = connection.execute(
                    text("""
                        INSERT INTO financial_periods (
                            company_id,
                            financial_year,
                            reporting_scope,
                            currency,
                            start_date,
                            end_date
                        )
                        VALUES (
                            :company_id,
                            :financial_year,
                            :reporting_scope,
                            'INR',
                            :start_date,
                            :end_date
                        )
                        ON CONFLICT (
                            company_id,
                            financial_year,
                            reporting_scope
                        )
                        DO UPDATE SET
                            currency = EXCLUDED.currency
                        RETURNING id
                    """),
                    {
                        "company_id": company_id,
                        "financial_year": fiscal_year,
                        "reporting_scope": basis,
                        "start_date": start_date,
                        "end_date": end_date
                    }
                ).scalar_one()

                metric_code = str(row["metric"]).strip()

                metric_name = metric_code.replace(
                    "_", " "
                ).title()

                category = get_category(metric_code)

                metric_id = connection.execute(
                    text("""
                        INSERT INTO financial_metrics (
                            metric_code,
                            metric_name,
                            category,
                            is_bank_specific
                        )
                        VALUES (
                            :metric_code,
                            :metric_name,
                            :category,
                            :is_bank_specific
                        )
                        ON CONFLICT (metric_code)
                        DO UPDATE SET
                            metric_name = EXCLUDED.metric_name
                        RETURNING id
                    """),
                    {
                        "metric_code": metric_code,
                        "metric_name": metric_name,
                        "category": category,
                        "is_bank_specific": (
                            category == "banking"
                        )
                    }
                ).scalar_one()

                value = parse_value(row["value"])

                statement_type = str(
                    row["statement_type"]
                ).strip().lower()

                existing = connection.execute(
                    text("""
                        SELECT id
                        FROM financial_values
                        WHERE period_id = :period_id
                          AND metric_id = :metric_id
                          AND statement_type = :statement_type
                    """),
                    {
                        "period_id": period_id,
                        "metric_id": metric_id,
                        "statement_type": statement_type
                    }
                ).fetchone()

                connection.execute(
                    text("""
                        INSERT INTO financial_values (
                            period_id,
                            metric_id,
                            statement_type,
                            value,
                            unit,
                            reporting_basis,
                            source_file,
                            source_page,
                            extraction_method
                        )
                        VALUES (
                            :period_id,
                            :metric_id,
                            :statement_type,
                            :value,
                            :unit,
                            :reporting_basis,
                            :source_file,
                            :source_page,
                            :extraction_method
                        )
                        ON CONFLICT (
                            period_id,
                            metric_id,
                            statement_type
                        )
                        DO UPDATE SET
                            value = EXCLUDED.value,
                            unit = EXCLUDED.unit,
                            source_file = EXCLUDED.source_file,
                            source_page = EXCLUDED.source_page,
                            extraction_method =
                                EXCLUDED.extraction_method,
                            updated_at = CURRENT_TIMESTAMP
                    """),
                    {
                        "period_id": period_id,
                        "metric_id": metric_id,
                        "statement_type": statement_type,
                        "value": value,
                        "unit": row.get("unit"),
                        "reporting_basis": row.get(
                            "reporting_basis"
                        ),
                        "source_file": row.get("source_file"),
                        "source_page": str(
                            row.get("source_page", "")
                        ),
                        "extraction_method": row.get(
                            "extraction_method"
                        )
                    }
                )

                if existing:
                    updated += 1
                else:
                    inserted += 1

            connection.execute(
                text("""
                    UPDATE ingestion_runs
                    SET inserted_records = :inserted,
                        updated_records = :updated,
                        status = 'success',
                        completed_at = CURRENT_TIMESTAMP
                    WHERE id = :run_id
                """),
                {
                    "inserted": inserted,
                    "updated": updated,
                    "run_id": run_id
                }
            )

        except Exception:

            connection.execute(
                text("""
                    UPDATE ingestion_runs
                    SET status = 'failed',
                        failed_records = :failed,
                        completed_at = CURRENT_TIMESTAMP
                    WHERE id = :run_id
                """),
                {
                    "failed": len(df) - inserted - updated,
                    "run_id": run_id
                }
            )

            raise

    print("\nPHASE 3 DATA INGESTION COMPLETE")

    print("Total records:", len(df))
    print("Inserted:", inserted)
    print("Updated:", updated)


if __name__ == "__main__":
    load_data()
