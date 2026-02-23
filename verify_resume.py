import argparse
from pathlib import Path

from pypdf import PdfReader


def _resolve(obj):
    return obj.get_object() if hasattr(obj, "get_object") else obj


def count_images_in_xobjects(xobjects) -> int:
    xobjects = _resolve(xobjects)
    if not xobjects:
        return 0

    total = 0
    for _, obj in xobjects.items():
        obj = _resolve(obj)
        subtype = obj.get("/Subtype")
        if subtype == "/Image":
            total += 1
        elif subtype == "/Form":
            resources = _resolve(obj.get("/Resources"))
            if resources and "/XObject" in resources:
                total += count_images_in_xobjects(resources["/XObject"])
    return total


def verify(pdf_path: Path):
    if not pdf_path.exists():
        raise FileNotFoundError(f"Missing PDF: {pdf_path}")
    if pdf_path.stat().st_size == 0:
        raise ValueError(f"Empty PDF file: {pdf_path}")

    reader = PdfReader(str(pdf_path))
    page_count = len(reader.pages)
    if page_count != 1:
        raise ValueError(f"Expected 1 page, found {page_count}")

    page = reader.pages[0]
    text = page.extract_text() or ""
    expected_terms = [
        "Marlakunta Kedhareswer Naidu",
        "SUMMARY",
        "EXPERIENCE",
        "PROJECTS",
    ]
    missing = [term for term in expected_terms if term not in text]
    if missing:
        raise ValueError(f"Missing expected text terms: {missing}")

    resources = _resolve(page.get("/Resources"))
    image_count = 0
    if resources and "/XObject" in resources:
        image_count = count_images_in_xobjects(resources["/XObject"])
    if image_count < 1:
        raise ValueError("No embedded image found in PDF (expected profile badge image).")

    print("Verification passed")
    print(f"- File: {pdf_path}")
    print(f"- Size: {pdf_path.stat().st_size} bytes")
    print(f"- Pages: {page_count}")
    print(f"- Embedded images: {image_count}")


def main():
    parser = argparse.ArgumentParser(description="Verify generated resume PDF output.")
    parser.add_argument(
        "--pdf",
        default="output/resume.pdf",
        help="Path to the generated PDF.",
    )
    args = parser.parse_args()
    verify(Path(args.pdf))


if __name__ == "__main__":
    main()
