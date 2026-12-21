from pathlib import Path
import fitz
import json
import csv

ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = ROOT / "data" / "raw" / "annual_reports"
OUTPUT_DIR = ROOT / "data" / "processed" / "targeted_statements"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TARGETS = {
    "TCS_FY2024-25.pdf": {
        "balance_sheet": [180],
        "income_statement": [181],
        "cash_flow_statement": [184, 185]
    },
    "TCS_FY2025-26.pdf": {
        "balance_sheet": [167],
        "income_statement": [168],
        "cash_flow_statement": [173, 174]
    }
}

manifest = []

for report, statements in TARGETS.items():

    pdf_path = REPORT_DIR / "TCS" / report

    if not pdf_path.exists():
        print(f"[MISSING] {report}")
        continue

    doc = fitz.open(pdf_path)

    print(f"\nProcessing: {report}")

    for statement, pages in statements.items():

        output_file = OUTPUT_DIR / (
            report.replace(".pdf", "") +
            "_" + statement + ".txt"
        )

        with output_file.open("w", encoding="utf-8") as f:

            for page_number in pages:

                if page_number < 1 or page_number > len(doc):
                    print(f"[INVALID PAGE] {page_number}")
                    continue

                page = doc[page_number - 1]
                text = page.get_text("text", sort=True)

                f.write("\n" + "=" * 80 + "\n")
                f.write(f"REPORT: {report}\n")
                f.write(f"STATEMENT: {statement}\n")
                f.write(f"PDF PAGE: {page_number}\n")
                f.write("=" * 80 + "\n\n")
                f.write(text)

                manifest.append({
                    "report": report,
                    "statement_type": statement,
                    "pdf_page": page_number,
                    "characters": len(text),
                    "output_file": output_file.name
                })

                print(
                    f"{statement} | Page {page_number} | "
                    f"{len(text)} characters"
                )

    doc.close()

with (OUTPUT_DIR / "targeted_page_manifest.csv").open(
    "w", newline="", encoding="utf-8-sig"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=[
            "report",
            "statement_type",
            "pdf_page",
            "characters",
            "output_file"
        ]
    )
    writer.writeheader()
    writer.writerows(manifest)

print("\n========== TARGETED EXTRACTION COMPLETE ==========")
print("Pages extracted:", len(manifest))
print("Output directory:", OUTPUT_DIR)
