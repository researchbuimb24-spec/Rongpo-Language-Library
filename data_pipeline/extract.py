"""PDF and OCR extraction hooks for public-domain scanned grammars (e.g. LSI 1909)."""

from __future__ import annotations

from pathlib import Path


def extract_text_from_pdf(pdf_path: str | Path, output_txt: str | Path | None = None) -> str:
    """Extract embedded text from a PDF using ``pypdf`` if installed.

    Raises a clear ``RuntimeError`` with install instructions if optional OCR/PDF
    dependencies are missing.
    """
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    try:
        from pypdf import PdfReader  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "PDF extraction requires optional dependency 'pypdf'. "
            "Install it with: pip install pypdf"
        ) from exc

    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    text = "\n\n".join(pages)
    if output_txt is not None:
        out = Path(output_txt)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    return text


def ocr_image_stub(image_path: str | Path, lang: str = "eng+hin+san") -> str:
    """OCR a scanned grammar page via ``pytesseract`` if installed."""
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")
    try:
        import pytesseract  # type: ignore[import-not-found]
        from PIL import Image  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "OCR requires optional dependencies 'pytesseract' and 'pillow' "
            "plus the system Tesseract binary (with Hindi/English traineddata)."
        ) from exc
    return str(pytesseract.image_to_string(Image.open(path), lang=lang))
