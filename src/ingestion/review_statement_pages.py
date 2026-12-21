from pathlib import Path
import csv
import re

ROOT = Path(__file__).resolve().parents[2]

TEXT_DIR = ROOT / "data" / "raw" / "extracted_text_batch"
CANDIDATE_FILE = (
    ROOT / "data" / "processed" /
    "statement_candidates" / "statement_candidate_pages.csv"
)

OUTPUT_DIR = ROOT / "data" / "processed" / "statement_review"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def load_pages(path):
    text = path.read_text(encoding="utf-8", errors="replace")

    parts = re.split(
        r"={10,}\s*\nPDF PAGE:\s*(\d+)\s*\n={10,}\s*\n",
        text
    )

    pages = {}

    for i in range(1, len(parts), 2):
        page_no = int(parts[i])
        page_text = parts[i + 1] if i + 1 < len(parts) else ""
        pages[page_no] = page_text

    return pages


def score_page(text, statement):
    t = text.lower()
    score = 0

    positive = {
        "balance_sheet": [
            "total assets",
            "total equity",
            "total liabilities",
            "current assets",
            "non-current assets",
            "equity and liabilities"
        ],
        "income_statement": [
            "revenue from operations",
            "total income",
            "total expenses",
            "profit before tax",
            "profit for the year",
            "earnings per share"
        ],
        "cash_flow_statement": [
            "operating activities",
            "investing activities",
            "financing activities",
            "net increase in cash",
            "cash and cash equivalents",
            "cash flows generated from operations"
        ]
    }

    for keyword in positive.get(statement, []):
        if keyword in t:
            score += 2

    if "consolidated" in t:
        score += 5

    if "standalone" in t:
        score -= 5

    if "contents" in t or "table of contents" in t:
        score -= 4

    if "independent auditor" in t:
        score -= 3

    number_count = len(re.findall(r"\b\d[\d,]*(?:\.\d+)?\b", text))

    if number_count >= 10:
        score += 2

    return score


all_reviews = []

with CANDIDATE_FILE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    candidates = list(csv.DictReader(f))

for report in sorted(set(r["report"] for r in candidates)):
    ticker = report.split("_")[0]
    text_path = TEXT_DIR / ticker / report

    if not text_path.exists():
        continue

    pages = load_pages(text_path)

    report_candidates = [
        r for r in candidates if r["report"] == report
    ]

    for row in report_candidates:
        statement = row["statement_type"]
        page_no = int(row["pdf_page"])
        page_text = pages.get(page_no, "")

        score = score_page(page_text, statement)

        all_reviews.append({
            "report": report,
            "pdf_page": page_no,
            "statement_type": statement,
            "score": score,
            "page_characters": len(page_text),
            "page_text": page_text
        })

# Save ranked candidate CSV
ranked = sorted(
    all_reviews,
    key=lambda x: (
        x["report"],
        x["statement_type"],
        -x["score"]
    )
)

csv_path = OUTPUT_DIR / "ranked_statement_candidates.csv"

with csv_path.open(
    "w", newline="", encoding="utf-8-sig"
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "report", "pdf_page", "statement_type",
            "score", "page_characters"
        ]
    )
    writer.writeheader()

    for r in ranked:
        writer.writerow({
            k: r[k] for k in [
                "report", "pdf_page", "statement_type",
                "score", "page_characters"
            ]
        })

# Save readable review document
review_path = OUTPUT_DIR / "statement_page_review.txt"

with review_path.open("w", encoding="utf-8") as f:
    for r in ranked:
        f.write("\n" + "=" * 90 + "\n")
        f.write(
            f"REPORT: {r['report']} | "
            f"PDF PAGE: {r['pdf_page']} | "
            f"TYPE: {r['statement_type']} | "
            f"SCORE: {r['score']}\n"
        )
        f.write("=" * 90 + "\n")
        f.write(r["page_text"][:4000])
        f.write("\n")

print("\n========== REVIEW ENGINE SUMMARY ==========")
print("Total candidate pages:", len(ranked))
print("Ranked CSV:", csv_path)
print("Review text:", review_path)

for statement in [
    "balance_sheet",
    "income_statement",
    "cash_flow_statement"
]:
    selected = [
        r for r in ranked
        if r["statement_type"] == statement
    ]

    print(f"\n{statement}: {len(selected)} candidates")

    for r in selected[:8]:
        print(
            f"  Page {r['pdf_page']} | "
            f"Score {r['score']} | {r['report']}"
        )
