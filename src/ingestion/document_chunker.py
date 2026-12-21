import json
import re
import logging

from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.ingestion.document_cleaner import clean_document_text


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "processed" / "extracted_text"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "chunks"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    length_function=len,
    separators=["\n\n", "\n", ". ", " ", ""]
)


def extract_financial_year(filename: str) -> str:
    """Extract financial year from the PDF filename."""

    match = re.search(r"FY\d{4}-\d{2}", filename, re.IGNORECASE)

    if match:
        return match.group(0).upper()

    return "UNKNOWN"


def process_extracted_file(json_path: Path) -> int:
    """Clean and chunk one extracted annual report."""

    logger.info("Processing: %s", json_path.name)

    with json_path.open("r", encoding="utf-8") as file:
        document = json.load(file)

    ticker = document["ticker"]
    source_file = document["source_file"]

    financial_year = (
        document.get("financial_year")
        or extract_financial_year(source_file)
    )

    all_chunks = []

    for page in document["pages"]:

        page_number = page["page_number"]

        cleaned_text = clean_document_text(page["text"])

        if not cleaned_text:
            continue

        page_chunks = text_splitter.split_text(cleaned_text)

        for chunk_index, chunk_text in enumerate(page_chunks, start=1):

            chunk_id = (
                f"{ticker}_{financial_year}_"
                f"P{page_number:03d}_C{chunk_index:03d}"
            )

            chunk_record = {
                "ticker": ticker,
                "financial_year": financial_year,
                "page_number": page_number,
                "source_file": source_file,
                "chunk_id": chunk_id,
                "chunk_index": chunk_index,
                "text": chunk_text,
                "character_count": len(chunk_text)
            }

            all_chunks.append(chunk_record)

    output_directory = OUTPUT_DIR / ticker
    output_directory.mkdir(parents=True, exist_ok=True)

    output_path = output_directory / f"{json_path.stem}.jsonl"

    with output_path.open("w", encoding="utf-8") as file:

        for chunk in all_chunks:
            file.write(
                json.dumps(chunk, ensure_ascii=False) + "\n"
            )

    logger.info(
        "Completed %s | Chunks: %s | Output: %s",
        source_file,
        len(all_chunks),
        output_path
    )

    return len(all_chunks)


def process_all_documents():

    json_files = list(INPUT_DIR.rglob("*.json"))

    if not json_files:
        logger.warning("No extracted JSON files found.")
        return

    total_chunks = 0

    for json_path in json_files:

        try:
            total_chunks += process_extracted_file(json_path)

        except Exception:
            logger.exception(
                "Failed to process %s",
                json_path.name
            )

    logger.info(
        "CHUNKING COMPLETED | Total chunks: %s",
        total_chunks
    )


if __name__ == "__main__":
    process_all_documents()
