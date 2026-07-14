#!/usr/bin/env python3
"""
digitize_book.py — turn a folder of scanned book-page images (or a scanned PDF)
into a single searchable PDF, using OCR tuned for old German text (Fraktur /
blackletter and modern Antiqua).

USAGE
-----
    # From a folder of page images (jpg/png/tif), sorted by filename:
    python3 digitize_book.py --input ./scans --output book_searchable.pdf

    # From an existing scanned (image-only) PDF:
    python3 digitize_book.py --input scanned_book.pdf --output book_searchable.pdf

    # Also dump a plain-text transcript alongside the PDF:
    python3 digitize_book.py --input ./scans --output book.pdf --txt book.txt

    # Force a specific language mix (default: deu+Fraktur, good for most
    # 18th/19th century German books). Use "deu" alone for modern Antiqur type,
    # or "deu+Fraktur+eng" for mixed-language books:
    python3 digitize_book.py --input ./scans --output book.pdf --lang deu+Fraktur

NOTES
-----
- Page order = alphabetical sort of filenames. Name your scans like
  page_001.jpg, page_002.jpg, ... to keep them in order.
- The OCR text layer is invisible and sits behind the original page image,
  so the PDF looks exactly like your scans but is searchable/copyable.
- OCR accuracy on Fraktur is inherently imperfect (60-90% depending on scan
  quality/print condition) — good enough for full-text search, not a
  substitute for careful manual transcription of individual pages.
"""

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}


def find_tessdata_dir() -> str:
    """Locate the high-quality tessdata directory shipped alongside this script,
    falling back to the system default if not present."""
    local = Path(__file__).parent / "tessdata_hq"
    if local.exists() and (local / "deu.traineddata").exists():
        return str(local)
    return ""  # let tesseract use its system default


def gather_input_images(input_path: Path, workdir: Path) -> list[Path]:
    """Return a sorted list of page image paths. If input_path is a PDF,
    rasterize it to images first."""
    if input_path.is_dir():
        pages = sorted(p for p in input_path.iterdir() if p.suffix.lower() in IMAGE_EXTS)
        if not pages:
            sys.exit(f"No images found in {input_path} (looked for {IMAGE_EXTS})")
        return pages

    if input_path.suffix.lower() == ".pdf":
        from pdf2image import convert_from_path

        print(f"Rasterizing {input_path.name} to page images...")
        images = convert_from_path(str(input_path), dpi=300)
        pages = []
        for i, img in enumerate(images, start=1):
            out = workdir / f"page_{i:04d}.png"
            img.save(out, "PNG")
            pages.append(out)
        return pages

    sys.exit(f"Input must be a directory of images or a .pdf file, got: {input_path}")


def ocr_page_to_pdf(image_path: Path, out_base: Path, lang: str, tessdata_dir: str, dpi: int) -> Path:
    """Run tesseract on a single page image, producing a one-page searchable PDF."""
    cmd = ["tesseract", str(image_path), str(out_base), "--dpi", str(dpi), "-l", lang]
    if tessdata_dir:
        cmd += ["--tessdata-dir", tessdata_dir]
    cmd += ["pdf"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ! tesseract failed on {image_path.name}: {result.stderr.strip()}", file=sys.stderr)
    return out_base.with_suffix(".pdf")


def ocr_page_to_text(image_path: Path, lang: str, tessdata_dir: str, dpi: int) -> str:
    cmd = ["tesseract", str(image_path), "stdout", "--dpi", str(dpi), "-l", lang]
    if tessdata_dir:
        cmd += ["--tessdata-dir", tessdata_dir]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, help="Folder of page images, or a scanned PDF")
    ap.add_argument("--output", required=True, help="Path to write the final searchable PDF")
    ap.add_argument("--txt", default=None, help="Optional path to also write a plain-text transcript")
    ap.add_argument("--lang", default="deu+Fraktur",
                     help="Tesseract language(s), e.g. deu+Fraktur (default), deu, deu+Fraktur+eng")
    ap.add_argument("--dpi", type=int, default=300, help="DPI to assume for images that lack DPI metadata")
    args = ap.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    tessdata_dir = find_tessdata_dir()
    if tessdata_dir:
        print(f"Using high-quality tessdata models from {tessdata_dir}")
    else:
        print("Using system default tessdata (run download_models.sh for better Fraktur accuracy)")

    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        pages = gather_input_images(input_path, workdir)
        print(f"Found {len(pages)} page(s). Running OCR (lang={args.lang})...")

        writer = PdfWriter()
        transcript_parts = []

        for i, page_img in enumerate(pages, start=1):
            print(f"  [{i}/{len(pages)}] {page_img.name}")
            out_base = workdir / f"ocr_{i:04d}"
            page_pdf = ocr_page_to_pdf(page_img, out_base, args.lang, tessdata_dir, args.dpi)
            if page_pdf.exists():
                reader = PdfReader(str(page_pdf))
                for pg in reader.pages:
                    writer.add_page(pg)
            else:
                print(f"    ! skipping page {i}, OCR PDF was not produced")

            if args.txt:
                text = ocr_page_to_text(page_img, args.lang, tessdata_dir, args.dpi)
                transcript_parts.append(f"--- Page {i} ({page_img.name}) ---\n{text}")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "wb") as f:
            writer.write(f)
        print(f"\nWrote searchable PDF: {output_path} ({len(writer.pages)} pages)")

        if args.txt:
            Path(args.txt).write_text("\n\n".join(transcript_parts), encoding="utf-8")
            print(f"Wrote transcript: {args.txt}")


if __name__ == "__main__":
    main()
