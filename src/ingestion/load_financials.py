import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR /
    "data/processed/financial_statements/cleaned_financial_data.csv"
)

OUTPUT_FILE = (
    BASE_DIR /
    "data/processed/validated/postgres_ready_financial_data.csv"
)


def prepare_financial_data():

    df = pd.read_csv(INPUT_FILE)

    df = df.sort_values(
        by=[
            "ticker",
            "financial_year",
            "statement_type",
            "metric"
        ]
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("PostgreSQL-ready dataset generated.")

    print("Records:", len(df))

    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":

    prepare_financial_data()
