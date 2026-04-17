# pipeline.py  –  process one incoming book PDF end-to-end
#
# Given:   rotator/20251101195910_001.pdf
# Produces: rotator/MyDogs_landscape.pdf
#            rotator/MyDogs_landscape_right.jpg
#
# Future seam: wp_upload(landscape_pdf, cover_jpg, title) goes at the bottom.

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "rotator"))

from rotate_pdf import rotate_pdf
from crop_right_half import save_right_half_as_jpeg
from title_from_cover import extract_title, title_to_stem
from wp_upload import publish_book


def process_book(pdf_path: Path) -> tuple[Path, Path, str]:
    """Rotate, crop, and identify a book PDF.

    Returns (landscape_pdf, cover_jpg, title).
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(pdf_path)

    # Step 1 – rotate portrait -> landscape (use original stem as temp name)
    tmp_landscape = pdf_path.with_name(f"{pdf_path.stem}_landscape.pdf")
    print(f"  rotating  {pdf_path.name} -> {tmp_landscape.name}")
    rotate_pdf(pdf_path, tmp_landscape, degrees=90)

    # Step 2 – crop right half to JPEG cover
    print(f"  cropping  {tmp_landscape.name} -> cover JPEG")
    save_right_half_as_jpeg(tmp_landscape)
    tmp_cover = tmp_landscape.with_name(f"{tmp_landscape.stem}_right.jpg")

    # Step 3 – ask Claude to read the title from the cover
    print("  reading title from cover image ...")
    title = extract_title(tmp_cover)
    stem = title_to_stem(title)
    print(f"  title: '{title}'  ->  stem: '{stem}'")

    # Step 4 – rename everything to the proper title-based names
    folder = pdf_path.parent
    landscape_pdf = folder / f"{stem}_landscape.pdf"
    cover_jpg     = folder / f"{stem}_landscape_right.jpg"

    tmp_landscape.rename(landscape_pdf)
    tmp_cover.rename(cover_jpg)

    print(f"  done: {landscape_pdf.name}, {cover_jpg.name}")

    # Step 5 – upload to WordPress and create draft page
    page_url = publish_book(landscape_pdf, cover_jpg, title)

    return landscape_pdf, cover_jpg, title, page_url


if __name__ == "__main__":
    # Manual trigger: python pipeline.py rotator/20251101195910_001.pdf
    if len(sys.argv) != 2:
        print("Usage: python pipeline.py <path/to/book.pdf>")
        sys.exit(1)
    process_book(Path(sys.argv[1]))
