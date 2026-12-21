from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]

REPORT_DIR = BASE_DIR / "data" / "raw" / "annual_reports"

COMPANIES = [
    "TCS",
    "INFY",
    "WIPRO",
    "RELIANCE",
    "HDFCBANK"
]

YEARS = [
    "FY2021-22",
    "FY2022-23",
    "FY2023-24",
    "FY2024-25",
    "FY2025-26"
]


def collect_reports():

    records = []

    for company in COMPANIES:

        for year in YEARS:

            filename = f"{company}_{year}.pdf"
            filepath = REPORT_DIR / company / filename

            exists = filepath.is_file()

            records.append({
                "ticker": company,
                "financial_year": year,
                "filename": filename,
                "file_path": str(filepath),
                "exists": exists,
                "file_size_bytes": (
                    filepath.stat().st_size if exists else None
                )
            })

    df = pd.DataFrame(records)

    output = BASE_DIR / "data" / "raw" / "report_inventory.csv"
    output.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output, index=False)

    print("\n========== REPORT INVENTORY ==========")
    print(df.to_string(index=False))

    found = int(df["exists"].sum())
    missing = len(df) - found

    print("\n========== SUMMARY ==========")
    print(f"Total expected reports : {len(df)}")
    print(f"Reports found          : {found}")
    print(f"Reports missing        : {missing}")

    print(f"\nInventory saved: {output}")

    return df


if __name__ == "__main__":
    collect_reports()
