import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR /
    "data/processed/financial_statements/financial_data.csv"
)


def clean_financial_data():

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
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

    for column in required_columns:

        if column not in df.columns:

            raise ValueError(
                f"Missing column: {column}"
            )

    df["ticker"] = df["ticker"].str.strip().str.upper()

    df["metric"] = df["metric"].str.strip().str.lower()

    df["financial_year"] = (
        df["financial_year"].str.strip()
    )

    df["value"] = pd.to_numeric(
        df["value"],
        errors="coerce"
    )

    df = df.drop_duplicates(
        subset=[
            "ticker",
            "financial_year",
            "statement_type",
            "metric",
            "reporting_basis"
        ]
    )

    output = (
        BASE_DIR /
        "data/processed/financial_statements/cleaned_financial_data.csv"
    )

    df.to_csv(output, index=False)

    print("Cleaning completed.")

    print("Total records:", len(df))

    print("Missing values:", df.isnull().sum().sum())


if __name__ == "__main__":

    clean_financial_data()
