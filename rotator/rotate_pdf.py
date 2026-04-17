# rotate_pdf.py
from pathlib import Path
from pypdf import PdfReader, PdfWriter            # pip install pypdf

def rotate_pdf(src: str | Path,
               dst: str | Path,
               degrees: int = 90) -> None:
    """
    Rotate every page in *src* by *degrees* (multiples of 90) clockwise
    and save the result as *dst*.

    Parameters
    ----------
    src : str | Path
        Path to the source PDF.
    dst : str | Path
        Path to the rotated PDF to create.
    degrees : int, default 90
        Positive values rotate clockwise; negative, counter-clockwise.
        Allowed values: ±90, ±180, ±270, ±360 (mod 360 == 0 does nothing).
    """
    reader = PdfReader(src)
    writer = PdfWriter()

    for page in reader.pages:
        page.rotate(degrees)                      # ← unified API in pypdf ≥ 3.9
        writer.add_page(page)

    with open(dst, "wb") as fp:
        writer.write(fp)

if __name__ == "__main__":
    rotate_pdf("input.pdf", "output_rotated.pdf", 90)
    print("Rotated PDF saved to output_rotated.pdf")
