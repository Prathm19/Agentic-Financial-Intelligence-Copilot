import fitz
import pytesseract

from pathlib import Path
from PIL import Image


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PDF_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "annual_reports"
    / "TCS"
    / "TCS_FY2024-25.pdf"
)

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def main():

    with fitz.open(PDF_PATH) as document:

        for page_number in [2, 3]:

            page = document[page_number - 1]

            pix = page.get_pixmap(
                dpi=300,
                colorspace=fitz.csRGB,
                alpha=False
            )

            image = Image.frombytes(
                "RGB",
                [pix.width, pix.height],
                pix.samples
            )

            native_text = page.get_text("text", sort=True)

            ocr_text = pytesseract.image_to_string(
                image,
                lang="eng",
                config="--psm 3"
            )

            print("\n" + "=" * 60)
            print(f"PAGE {page_number}")
            print("=" * 60)

            print("\n--- NATIVE EXTRACTION ---")
            print(native_text[:1000])

            print("\n--- OCR EXTRACTION ---")
            print(ocr_text[:1000])


if __name__ == "__main__":
    main()
