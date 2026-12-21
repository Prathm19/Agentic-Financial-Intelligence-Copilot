from pathlib import Path
import re
import csv
import json

ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = ROOT / "data" / "processed" / "targeted_statements"
OUTPUT_DIR = ROOT / "data" / "processed" / "table_extraction"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

REPORTS = ["TCS_FY2024-25", "TCS_FY2025-26"]

STATEMENTS = [
    "balance_sheet",
    "income_statement",
    "cash_flow_statement"
]

# Matches numbers, commas, decimals, negatives and bracketed negatives.
NUMBER_PATTERN = re.compile(
    r'(?<![A-Za-z])'
    r'\(?-?\d[\d,]*(?:\.\d+)?\)?'
    r'(?![A-Za-z])'
)

def parse_number(token):
    token = token.strip().replace(",", "")

    if token in ("-", "--", ""):
        return None

    negative = token.startswith("(") and token.endswith(")")

    token = token.strip("()")

    try:
        value = float(token)
        return -abs(value) if negative else value
    except ValueError:
        return None

def extract_page_number(line):
    match = re.search(r"PDF PAGE:\s*(\d+)", line)
    return int(match.group(1)) if match else None

results = []

for report in REPORTS:
    for statement in STATEMENTS:

        filename = f"{report}_{statement}.txt"
        filepath = INPUT_DIR / filename

        if not filepath.exists():
            print(f"[MISSING] {filename}")
            continue

        print(f"[PROCESSING] {filename}")

        content = filepath.read_text(
            encoding="utf-8",
            errors="replace"
        )

        current_page = None

        for line_number, line in enumerate(
            content.splitlines(), start=1
        ):

            line = line.strip()

            if not line:
                continue

            page = extract_page_number(line)

            if page is not None:
                current_page = page
                continue

            # Ignore extraction separators and metadata.
            if line.startswith("="):
                continue

            if line.startswith(("REPORT:", "STATEMENT:", "PDF PAGE:")):
                continue

            tokens = NUMBER_PATTERN.findall(line)

            if not tokens:
                continue

            values = [
                parse_number(token)
                for token in tokens
            ]

            values = [v for v in values if v is not None]

            if not values:
                continue

            # Remove numerical tokens from the original line
            # to retain a candidate metric label.
            label = NUMBER_PATTERN.sub("", line)
            label = re.sub(r"\s+", " ", label).strip(" :-|")

            if not label:
                continue

            results.append({
                "ticker": "TCS",
                "financial_year": report.replace("TCS_", ""),
                "statement_type": statement,
                "metric_label_original": label,
                "candidate_values": json.dumps(values),
                "value_count": len(values),
                "source_file": filename,
                "source_page": current_page,
                "source_line": line_number,
                "verification_status": "PENDING_REVIEW"
            })

output_file = OUTPUT_DIR / "financial_table_candidates.csv"

fields = [
    "ticker",
    "financial_year",
    "statement_type",
    "metric_label_original",
    "candidate_values",
    "value_count",
    "source_file",
    "source_page",
    "source_line",
    "verification_status"
]

with output_file.open(
    "w",
    newline="",
    encoding="utf-8-sig"
) as f:

    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

print("\n========== EXTRACTION COMPLETE ==========")
print("Candidate rows:", len(results))
print("Output:", output_file)
print("Status: PENDING REVIEW")
