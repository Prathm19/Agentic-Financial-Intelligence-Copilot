from pathlib import Path
import pandas as pd

from src.ingestion.collect_reports import (
    BASE_DIR,
    REPORT_DIR,
    COMPANIES,
    collect_reports
)

from src.ingestion.extractors.pdf_extractor import (
    save_extracted_text
)


OUTPUT_DIR = BASE_DIR / "data" / "raw" / "extracted_text"


def extract_all_reports():

    inventory_path = BASE_DIR / "data" / "raw" / "report_inventory.csv"

    # Generate inventory if it doesn't exist
    if not inventory_path.exists():
        collect_reports()

    inventory = pd.read_csv(inventory_path)

    available_reports = inventory[inventory["exists"] == True]

    total = 0
    failed = []

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("\n========== PDF EXTRACTION ==========")

    for _, report in available_reports.iterrows():

        pdf_file = Path(report["file_path"])

        if not pdf_file.is_file():
            failed.append(pdf_file.name)
            continue

        output_dir = OUTPUT_DIR / report["ticker"]
        output_dir.mkdir(parents=True, exist_ok=True)

        output_file = output_dir / f"{pdf_file.stem}.txt"

        try:
            pages = save_extracted_text(
                pdf_file,
                output_file
            )

            print(
                f"SUCCESS: {pdf_file.name} | Pages: {pages}"
            )

            total += 1

        except Exception as error:

            failed.append(pdf_file.name)

            print(
                f"FAILED: {pdf_file.name} | Error: {error}"
            )

    print("\n========== EXTRACTION SUMMARY ==========")
    print(f"Available PDFs : {len(available_reports)}")
    print(f"Successfully extracted : {total}")
    print(f"Failed : {len(failed)}")

    if failed:
        print("\nFailed files:")
        for filename in failed:
            print(filename)


if __name__ == "__main__":
    extract_all_reports()
