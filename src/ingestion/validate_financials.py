from pathlib import Path
import pandas as pd

from src.ingestion.validators.financial_validator import (
    validate_financial_data
)


BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR /
    "data/processed/financial_statements/cleaned_financial_data.csv"
)


def run_validation():

    df = pd.read_csv(INPUT_FILE)

    errors = validate_financial_data(df)

    report = pd.DataFrame({

        "validation_status": [
            "FAILED" if errors else "PASSED"
        ],

        "total_records": [len(df)],

        "total_errors": [len(errors)],

        "errors": ["; ".join(errors)]
    })

    output = (
        BASE_DIR /
        "data/processed/validated/validation_report.csv"
    )

    report.to_csv(output, index=False)

    print(report.to_string(index=False))


if __name__ == "__main__":

    run_validation()
