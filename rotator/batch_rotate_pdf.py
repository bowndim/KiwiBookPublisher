# batch_rotate_pdf.py
from pathlib import Path
from pypdf import PdfReader, PdfWriter          # pip install pypdf >= 3.9

def rotate_pdf(src: Path, dst: Path, degrees: int = 90) -> None:
    """
    Rotate every page in *src* by *degrees* clockwise and write to *dst*.
    """
    reader = PdfReader(src)
    writer = PdfWriter()

    for page in reader.pages:
        page.rotate(degrees)                    # unified API in pypdf ≥ 3.9
        writer.add_page(page)

    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "wb") as f:
        writer.write(f)

def batch_rotate(folder: str | Path = ".", degrees: int = 90) -> None:
    """
    Rotate every PDF in *folder* that does **not** already end with
    '_landscape.pdf'.  Output filenames get the '_landscape' suffix.
    """
    folder = Path(folder)
    for pdf in folder.glob("*.pdf"):
        if pdf.stem.endswith("_landscape"):
            continue                            # skip previously-rotated files
        dst = pdf.with_name(f"{pdf.stem}_landscape{pdf.suffix}")
        rotate_pdf(pdf, dst, degrees)
        print(f"✓ {dst.name} created")

if __name__ == "__main__":
    # Change degrees here if you want –90, 180, etc.
    batch_rotate(".", degrees=90)
