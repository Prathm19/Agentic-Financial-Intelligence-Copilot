from pathlib import Path
import re
import csv
import json

ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = ROOT / "data" / "raw" / "extracted_text_batch"
OUTPUT_DIR = ROOT / "data" / "processed" / "financial_statements"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PATTERNS = {
    "balance_sheet": [
        "total assets",
        "total equity",
        "total liabilities",
        "share capital",
        "retained earnings",
        "inventories",
        "trade receivables",
        "cash and cash equivalents",
        "property, plant and equipment",
        "goodwill",
        "borrowings",
        "current assets",
        "current liabilities",
    ],
    "income_statement": [
        "revenue from operations",
        "total income",
        "total expenses",
        "profit before tax",
        "profit for the year",
        "employee benefit expenses",
        "finance costs",
        "depreciation and amortisation",
        "other income",
        "earnings per share",
        "tax expense",
    ],
    "cash_flow_statement": [
        "net cash from operating activities",
        "net cash from investing activities",
        "net cash used in financing activities",
        "cash flows generated from operations",
        "cash and cash equivalents at beginning",
        "cash and cash equivalents at end",
        "net change in cash",
        "taxes paid",
        "depreciation and amortisation",
    ]
}

def parse_pages(path):
    text = path.read_text(encoding="utf-8", errors="replace")

    parts = re.split(
        r"={10,}\s*\nPDF PAGE:\s*(\d+)\s*\n={10,}\s*\n",
        text
    )

    pages = {}

    for i in range(1, len(parts), 2):
        page_number = int(parts[i])
        page_text = parts[i + 1] if i + 1 < len(parts) else ""
        pages[page_number] = page_text

    return pages


def extract_values(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    records = []

    for line in lines:
        cleaned = re.sub(r"\s+", " ", line).strip()

        # Avoid extracting page numbers and short numeric fragments.
        if len(cleaned) < 5:
            continue

        numbers = re.findall(
            r"(?<![A-Za-z])\(?-?\d[\d,]*(?:\.\d+)?\)?",
            cleaned
        )

        if not numbers:
            continue

        # Last numeric value is only a candidate.
        value_text = numbers[-1]

        try:
            value = float(
                value_text.replace(",", "")
                .replace("(", "-")
                .replace(")", "")
            )
        except ValueError:
            continue

        metric = cleaned.replace(value_text, "").strip(" :-–|")

        if not metric:
            continue

        records.append({
            "metric_raw": metric,
            "value_candidate": value,
            "source_line": cleaned
        })

    return records


all_records = {
    "balance_sheet": [],
    "income_statement": [],
    "cash_flow_statement": []
}

for file_path in sorted(INPUT_DIR.glob("*/*.txt")):

    ticker = file_path.parent.name
    report = file_path.stem
    financial_year = report.replace(ticker + "_", "")

    print(f"\nProcessing {report}")

    pages = parse_pages(file_path)

    for page_number, page_text in pages.items():

        normalized = re.sub(r"\s+", " ", page_text.lower())

        for statement_type, keywords in PATTERNS.items():

            matches = [
                keyword for keyword in keywords
                if keyword in normalized
            ]

            if not matches:
                continue

            extracted = extract_values(page_text)

            for item in extracted:

                metric_normalized = re.sub(
                    r"[^a-z0-9]+",
                    "_",
                    item["metric_raw"].lower()
                ).strip("_")

                all_records[statement_type].append({
                    "ticker": ticker,
                    "financial_year": financial_year,
                    "statement_type": statement_type,
                    "metric_raw": item["metric_raw"],
                    "metric_normalized_candidate": metric_normalized,
                    "value_candidate": item["value_candidate"],
                    "unit": "REVIEW_REQUIRED",
                    "reporting_basis": "REVIEW_REQUIRED",
                    "source_file": report.replace(".txt", ".pdf"),
                    "source_page": page_number,
                    "extraction_method": "pdf_text_candidate",
                    "matched_keywords": " | ".join(matches),
                    "source_line": item["source_line"],
                    "verification_status": "PENDING_REVIEW"
                })


fields = [
    "ticker",
    "financial_year",
    "statement_type",
    "metric_raw",
    "metric_normalized_candidate",
    "value_candidate",
    "unit",
    "reporting_basis",
    "source_file",
    "source_page",
    "extraction_method",
    "matched_keywords",
    "source_line",
    "verification_status"
]

for statement_type, records in all_records.items():

    output_file = OUTPUT_DIR / f"extracted_{statement_type}.csv"

    with output_file.open(
        "w", newline="", encoding="utf-8-sig"
    ) as f:

        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)

    print(f"{statement_type}: {len(records)} candidate records")


all_flat = [
    record
    for records in all_records.values()
    for record in records
]

review_file = OUTPUT_DIR / "financial_extraction_review.csv"

with review_file.open(
    "w", newline="", encoding="utf-8-sig"
) as f:

    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(all_flat)


summary = {
    "reports_processed": len(list(INPUT_DIR.glob("*/*.txt"))),
    "total_candidate_records": len(all_flat),
    "statements": {
        key: len(value)
        for key, value in all_records.items()
    },
    "verification_status": "PENDING_MANUAL_REVIEW"
}

with (OUTPUT_DIR / "extraction_summary.json").open(
    "w", encoding="utf-8"
) as f:
    json.dump(summary, f, indent=4)


print("\n========== EXTRACTION SUMMARY ==========")
print(json.dumps(summary, indent=4))
print("\nOutput directory:", OUTPUT_DIR)
