from pathlib import Path
import fitz
import csv
import json

ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = ROOT / "data" / "raw" / "annual_reports"
OUTPUT_DIR = ROOT / "data" / "raw" / "extracted_text_batch"
STATUS_FILE = ROOT / "data" / "raw" / "extraction_status.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

results = []

for pdf_path in sorted(REPORT_DIR.glob("*/*.pdf")):
    ticker = pdf_path.parent.name
    output_folder = OUTPUT_DIR / ticker
    output_folder.mkdir(parents=True, exist_ok=True)

    text_path = output_folder / f"{pdf_path.stem}.txt"
    metadata_path = output_folder / f"{pdf_path.stem}_pages.jsonl"

    try:
        doc = fitz.open(pdf_path)

        page_count = len(doc)
        total_chars = 0
        pages_with_text = 0

        with text_path.open("w", encoding="utf-8") as text_file, \
             metadata_path.open("w", encoding="utf-8") as metadata_file:

            for page_number, page in enumerate(doc, start=1):
                page_text = page.get_text("text", sort=True)
                char_count = len(page_text.strip())

                if char_count > 0:
                    pages_with_text += 1

                total_chars += char_count

                text_file.write(
                    f"\n\n{'=' * 30}\n"
                    f"PDF PAGE: {page_number}\n"
                    f"{'=' * 30}\n\n"
                )
                text_file.write(page_text)

                metadata_file.write(json.dumps({
                    "ticker": ticker,
                    "financial_year": pdf_path.stem.replace(
                        ticker + "_", ""
                    ),
                    "source_file": pdf_path.name,
                    "pdf_page": page_number,
                    "characters": char_count
                }, ensure_ascii=False) + "\n")

        doc.close()

        status = "SUCCESS" if pages_with_text > 0 else "NO_TEXT_FOUND"

        results.append({
            "ticker": ticker,
            "report": pdf_path.name,
            "pages": page_count,
            "pages_with_text": pages_with_text,
            "total_characters": total_chars,
            "status": status,
            "output_file": str(text_path)
        })

        print(
            f"[{status}] {pdf_path.name} | "
            f"Pages: {page_count} | "
            f"Text characters: {total_chars:,}"
        )

    except Exception as exc:
        results.append({
            "ticker": ticker,
            "report": pdf_path.name,
            "pages": 0,
            "pages_with_text": 0,
            "total_characters": 0,
            "status": f"ERROR: {exc}",
            "output_file": ""
        })

        print(f"[ERROR] {pdf_path.name}: {exc}")

with STATUS_FILE.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=[
        "ticker", "report", "pages", "pages_with_text",
        "total_characters", "status", "output_file"
    ])
    writer.writeheader()
    writer.writerows(results)

print("\n========== EXTRACTION SUMMARY ==========")
print("Reports processed:", len(results))
print("Successful:", sum(r["status"] == "SUCCESS" for r in results))
print("Errors:", sum(r["status"].startswith("ERROR") for r in results))
print("Status file:", STATUS_FILE)
print("Output directory:", OUTPUT_DIR)
