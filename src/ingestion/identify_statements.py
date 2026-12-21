from pathlib import Path
import csv
import re

ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = ROOT / "data" / "raw" / "extracted_text_batch"
OUTPUT_DIR = ROOT / "data" / "processed" / "statement_candidates"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PATTERNS = {
    "balance_sheet": [
        r"balance sheet",
        r"assets and liabilities",
        r"total assets",
        r"equity and liabilities"
    ],
    "income_statement": [
        r"statement of profit and loss",
        r"profit and loss",
        r"revenue from operations",
        r"profit before tax",
        r"total comprehensive income"
    ],
    "cash_flow_statement": [
        r"cash flow statement",
        r"statement of cash flows",
        r"net cash from operating activities",
        r"cash flows from investing activities",
        r"cash flows from financing activities"
    ],
    "notes_to_accounts": [
        r"notes to the consolidated financial statements",
        r"notes forming part of the financial statements",
        r"significant accounting policies"
    ]
}

def identify_pages(file_path):
    text = file_path.read_text(encoding="utf-8", errors="replace")

    sections = re.split(
        r"={10,}\s*\nPDF PAGE:\s*(\d+)\s*\n={10,}\s*\n",
        text
    )

    results = []

    for i in range(1, len(sections), 2):
        page_number = int(sections[i])
        page_text = sections[i + 1] if i + 1 < len(sections) else ""

        normalized = re.sub(r"\s+", " ", page_text.lower())

        for statement, patterns in PATTERNS.items():
            matched = [
                pattern for pattern in patterns
                if re.search(pattern, normalized)
            ]

            if matched:
                results.append({
                    "report": file_path.name,
                    "pdf_page": page_number,
                    "statement_type": statement,
                    "matched_keywords": " | ".join(matched),
                    "text_length": len(page_text.strip()),
                    "text_preview": normalized[:500]
                })

    return results


all_results = []

for file_path in sorted(INPUT_DIR.glob("*/*.txt")):
    print(f"\nScanning: {file_path.name}")

    results = identify_pages(file_path)
    all_results.extend(results)

    print(f"Candidate matches: {len(results)}")


output_file = OUTPUT_DIR / "statement_candidate_pages.csv"

fields = [
    "report",
    "pdf_page",
    "statement_type",
    "matched_keywords",
    "text_length",
    "text_preview"
]

with output_file.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(all_results)


print("\n========== STATEMENT IDENTIFICATION ==========")

for statement in PATTERNS:
    count = sum(
        r["statement_type"] == statement
        for r in all_results
    )
    print(f"{statement}: {count} candidate pages")

print("\nTotal candidate pages:", len(all_results))
print("Output:", output_file)
