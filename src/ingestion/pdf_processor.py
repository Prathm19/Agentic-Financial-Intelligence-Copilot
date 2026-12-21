import json
import re
import pymupdf as fitz
import pytesseract

from pathlib import Path
from PIL import Image


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "annual_reports"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "extracted_text"

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

OCR_DPI = 300
MIN_TEXT_LENGTH = 100

# Pages confirmed to have corrupted native extraction.
# Page numbers are 1-based.
OCR_FORCE_PAGES = {
    "TCS_FY2024-25.pdf": [2, 3],
}


def clean_text(text):
    if not text:
        return ""

    text = text.replace("\x00", " ")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def perform_ocr(page):
    pix = page.get_pixmap(
        dpi=OCR_DPI,
        colorspace=fitz.csRGB,
        alpha=False
    )

    image = Image.frombytes(
        "RGB",
        [pix.width, pix.height],
        pix.samples
    )

    return pytesseract.image_to_string(
        image,
        lang="eng",
        config="--psm 3"
    )


def extract_pdf(pdf_path):

    output_path = (
        OUTPUT_DIR
        / pdf_path.parent.name
        / f"{pdf_path.stem}.json"
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    pages_data = []
    empty_pages = []
    low_text_pages = []
    ocr_pages = []

    with fitz.open(pdf_path) as document:

        total_pages = len(document)

        print(f"\nProcessing: {pdf_path.name}")

        for page_index, page in enumerate(document):

            page_number = page_index + 1

            native_text = clean_text(
                page.get_text("text", sort=True)
            )

            final_text = native_text
            extraction_method = "native"

            force_ocr = (
                page_number
                in OCR_FORCE_PAGES.get(pdf_path.name, [])
            )

            needs_ocr = (
                force_ocr
                or len(native_text) < MIN_TEXT_LENGTH
            )



            if needs_ocr:

                ocr_text = clean_text(perform_ocr(page))

                # Always use OCR for manually confirmed corrupted pages.
                if force_ocr or len(ocr_text) > len(native_text):

                    if ocr_text:
                        final_text = ocr_text
                        extraction_method = "ocr"

                        ocr_pages.append(page_number)

                        print(f"OCR used: Page {page_number}")

            if not final_text:
                empty_pages.append(page_number)

            if len(final_text) < MIN_TEXT_LENGTH:
                low_text_pages.append(page_number)

            pages_data.append({
                "page_number": page_number,
                "text": final_text,
                "original_text": native_text,
                "extraction_method": extraction_method,
                "character_count": len(final_text),
                "extraction_status": (
                    "empty" if not final_text else "extracted"
                )
            })

    result = {
        "ticker": pdf_path.parent.name,
        "financial_year": pdf_path.stem.split("_", 1)[1],
        "source_file": pdf_path.name,
        "total_pages": total_pages,
        "extracted_pages": len(pages_data) - len(empty_pages),
        "empty_pages": empty_pages,
        "low_text_pages": low_text_pages,
        "ocr_pages": ocr_pages,
        "pages": pages_data
    }

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            result,
            file,
            ensure_ascii=False,
            indent=2
        )

    print(
        f"Completed {pdf_path.name} | "
        f"Pages: {total_pages} | "
        f"OCR: {len(ocr_pages)} | "
        f"Empty: {len(empty_pages)}"
    )


def process_all_reports():

    pdf_files = list(INPUT_DIR.rglob("*.pdf"))

    print(f"Found {len(pdf_files)} PDF reports.")

    for pdf_path in pdf_files:
        extract_pdf(pdf_path)

    print("\nPDF processing completed.")


if __name__ == "__main__":
    process_all_reports()
