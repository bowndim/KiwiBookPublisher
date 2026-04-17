# crop_right_half.py
# Requires:  pip install pymupdf        (PyMuPDF ≥ 1.24)

from pathlib import Path
import fitz                              # PyMuPDF

def save_right_half_as_jpeg(pdf_path: Path, dpi: int = 150) -> None:
    """Crop the right half of the first page of *pdf_path* and save it as JPEG."""
    with fitz.open(pdf_path) as doc:
        page = doc.load_page(0)          # first (0-based) page
        full = page.rect                 # (x0, y0, x1, y1)
        right = fitz.Rect(full.width / 2, 0, full.width, full.height)
        pix = page.get_pixmap(clip=right, dpi=dpi)
        jpeg_path = pdf_path.with_name(f"{pdf_path.stem}_right.jpg")
        pix.save(jpeg_path)
        print(f"  done: {jpeg_path.name}")

def batch_crop(folder: str | Path = ".", dpi: int = 150) -> None:
    """Process every *_landscape.pdf in *folder*."""
    for pdf in Path(folder).glob("*_landscape.pdf"):
        save_right_half_as_jpeg(pdf, dpi)

if __name__ == "__main__":
    batch_crop(".", dpi=150)             # adjust dpi if you want
