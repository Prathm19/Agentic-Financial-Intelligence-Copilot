import fitz
from pathlib import Path


def extract_pdf_text(pdf_path):

    pdf_path = Path(pdf_path)

    document = fitz.open(pdf_path)

    extracted_pages = []

    for page_number, page in enumerate(document):

        text = page.get_text("text")

        extracted_pages.append({
            "page_number": page_number + 1,
            "text": text
        })

    document.close()

    return extracted_pages


def save_extracted_text(pdf_path, output_path):

    pages = extract_pdf_text(pdf_path)

    output_path = Path(output_path)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(output_path, "w", encoding="utf-8") as file:

        for page in pages:

            file.write(
                f"\n\n===== PAGE {page['page_number']} =====\n"
            )

            file.write(page["text"])

    return len(pages)
