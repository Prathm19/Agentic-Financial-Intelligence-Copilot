import pandas as pd


REQUIRED_COLUMNS = [
    "ticker",
    "financial_year",
    "statement_type",
    "metric",
    "value",
    "unit",
    "reporting_basis",
    "source_file",
    "source_page"
]


def validate_financial_data(df):

    errors = []

    for column in REQUIRED_COLUMNS:

        if column not in df.columns:

            errors.append(
                f"Missing column: {column}"
            )

    if errors:

        return errors

    if df["ticker"].isnull().any():

        errors.append("Missing company ticker.")

    if df["financial_year"].isnull().any():

        errors.append("Missing financial year.")

    if df["metric"].isnull().any():

        errors.append("Missing financial metric.")

    if df["value"].isnull().any():

        errors.append("Missing financial values.")

    duplicate_columns = [
        "ticker",
        "financial_year",
        "statement_type",
        "metric",
        "reporting_basis"
    ]

    if df.duplicated(
        subset=duplicate_columns
    ).any():

        errors.append("Duplicate financial records.")

    if df["source_file"].isnull().any():

        errors.append("Missing source references.")

    if df["source_page"].isnull().any():

        errors.append("Missing source page references.")

    return errors
