from pathlib import Path
import re
import csv

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data" / "processed" / "targeted_statements"
OUTPUT = SOURCE / "statement_audit"

OUTPUT.mkdir(parents=True, exist_ok=True)

reports = [
    "TCS_FY2024-25",
    "TCS_FY2025-26"
]

statements = [
    "balance_sheet",
    "income_statement",
    "cash_flow_statement"
]

manifest = []
combined = []

for report in reports:
    for statement in statements:

        filename = f"{report}_{statement}.txt"
        path = SOURCE / filename

        print("\n" + "=" * 90)
        print(f"FILE: {filename}")
        print("=" * 90)

        if not path.exists():
            print("[MISSING FILE]")
            continue

        content = path.read_text(encoding="utf-8")

        # Identify likely statement headings and reporting basis
        heading_patterns = [
            r"(?i)consolidated.{0,80}",
            r"(?i)standalone.{0,80}",
            r"(?i)balance sheet",
            r"(?i)statement of profit and loss",
            r"(?i)income statement",
            r"(?i)cash flow statement",
            r"(?i)financial statements",
            r"(?i)₹.{0,50}",
            r"(?i)inr.{0,50}",
            r"(?i)in millions.{0,30}",
            r"(?i)in lakhs.{0,30}",
            r"(?i)in crores.{0,30}"
        ]

        matches = []
        for pattern in heading_patterns:
            matches.extend(re.findall(pattern, content))

        print("\nPOSSIBLE HEADINGS / UNIT INDICATORS:")
        for item in dict.fromkeys(matches):
            print("-", item.strip())

        print("\nEXTRACTED CONTENT:\n")
        print(content)

        combined.append(
            f"\n\n{'=' * 100}\n"
            f"FILE: {filename}\n"
            f"{'=' * 100}\n\n"
            f"{content}"
        )

        manifest.append({
            "report": report,
            "statement_type": statement,
            "filename": filename,
            "characters": len(content),
            "status": "EXTRACTED"
        })

(OUTPUT / "all_statements_audit.txt").write_text(
    "\n".join(combined),
    encoding="utf-8"
)

with (OUTPUT / "statement_audit_manifest.csv").open(
    "w", newline="", encoding="utf-8-sig"
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "report",
            "statement_type",
            "filename",
            "characters",
            "status"
        ]
    )
    writer.writeheader()
    writer.writerows(manifest)

print("\n========== STATEMENT AUDIT COMPLETE ==========")
print("Files inspected:", len(manifest))
print("Audit output:", OUTPUT)
