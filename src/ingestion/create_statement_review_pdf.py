from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = ROOT / "data" / "raw" / "annual_reports" / "TCS"
OUTPUT_DIR = ROOT / "data" / "processed" / "table_extraction"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TARGETS = {
    "TCS_FY2024-25.pdf": [180, 181, 184, 185],
    "TCS_FY2025-26.pdf": [167, 168, 173, 174]
}

output = fitz.open()

for filename, pages in TARGETS.items():

    path = REPORT_DIR / filename

    if not path.exists():
        print("[MISSING]", filename)
        continue

    source = fitz.open(path)

    for page_number in pages:

        if page_number > len(source):
            print("[INVALID PAGE]", filename, page_number)
            continue

        output.insert_pdf(
            source,
            from_page=page_number - 1,
            to_page=page_number - 1
        )

        print(f"[ADDED] {filename} | Original PDF page {page_number}")

    source.close()

destination = OUTPUT_DIR / "TCS_targeted_financial_statements_review.pdf"

output.save(destination)
output.close()

print("\nReview PDF created:", destination)
