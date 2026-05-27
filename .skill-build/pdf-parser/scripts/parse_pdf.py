#!/usr/bin/env python3
"""Parse a PDF into page-aware JSON and text files.

Optional dependencies:
  - PyMuPDF: pip install pymupdf
  - pdfplumber: pip install pdfplumber
  - pypdf: pip install pypdf
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class PageResult:
    page_number: int
    text: str = ""
    tables: list[list[list[str | None]]] = field(default_factory=list)
    images: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def import_optional(module_name: str) -> Any | None:
    try:
        return __import__(module_name)
    except Exception:
        return None


def normalize_text(text: str) -> str:
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    return "\n".join(lines).strip()


def ensure_out_dirs(out_dir: Path) -> tuple[Path, Path]:
    pages_dir = out_dir / "pages"
    images_dir = out_dir / "images"
    pages_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)
    return pages_dir, images_dir


def extract_with_pymupdf(
    pdf_path: Path,
    include_images: bool,
    render_pages: bool,
    images_dir: Path,
    dpi: int,
) -> tuple[dict[str, Any], list[PageResult], list[str]]:
    fitz = import_optional("fitz")
    if fitz is None:
        raise RuntimeError("PyMuPDF is not installed. Install with: pip install pymupdf")

    warnings: list[str] = []
    pages: list[PageResult] = []
    with fitz.open(pdf_path) as doc:
        metadata = dict(doc.metadata or {})
        if doc.is_encrypted:
            warnings.append("PDF is encrypted; extraction may be incomplete.")

        for index, page in enumerate(doc, start=1):
            page_result = PageResult(page_number=index)
            try:
                page_result.text = normalize_text(page.get_text("text") or "")
            except Exception as exc:
                page_result.warnings.append(f"text extraction failed: {exc}")

            if include_images:
                try:
                    page_images = page.get_images(full=True)
                    for image_index, image_info in enumerate(page_images, start=1):
                        xref = image_info[0]
                        extracted = doc.extract_image(xref)
                        ext = extracted.get("ext", "bin")
                        image_name = f"page-{index:04d}-image-{image_index:02d}.{ext}"
                        image_path = images_dir / image_name
                        image_path.write_bytes(extracted["image"])
                        page_result.images.append(str(Path("images") / image_name))
                except Exception as exc:
                    page_result.warnings.append(f"embedded image extraction failed: {exc}")

            if render_pages:
                try:
                    zoom = dpi / 72.0
                    matrix = fitz.Matrix(zoom, zoom)
                    pixmap = page.get_pixmap(matrix=matrix, alpha=False)
                    image_name = f"page-{index:04d}.png"
                    pixmap.save(images_dir / image_name)
                    page_result.images.append(str(Path("images") / image_name))
                except Exception as exc:
                    page_result.warnings.append(f"page rendering failed: {exc}")

            if not page_result.text:
                page_result.warnings.append("no extractable text found on page")
            pages.append(page_result)

    return metadata, pages, warnings


def extract_with_pypdf(pdf_path: Path) -> tuple[dict[str, Any], list[PageResult], list[str]]:
    pypdf = import_optional("pypdf")
    if pypdf is None:
        raise RuntimeError("pypdf is not installed. Install with: pip install pypdf")

    reader = pypdf.PdfReader(str(pdf_path))
    warnings: list[str] = []
    if reader.is_encrypted:
        warnings.append("PDF is encrypted; extraction may be incomplete.")

    metadata = {}
    try:
        metadata = {str(key): str(value) for key, value in (reader.metadata or {}).items()}
    except Exception as exc:
        warnings.append(f"metadata extraction failed: {exc}")

    pages: list[PageResult] = []
    for index, page in enumerate(reader.pages, start=1):
        page_result = PageResult(page_number=index)
        try:
            page_result.text = normalize_text(page.extract_text() or "")
        except Exception as exc:
            page_result.warnings.append(f"text extraction failed: {exc}")
        if not page_result.text:
            page_result.warnings.append("no extractable text found on page")
        pages.append(page_result)

    return metadata, pages, warnings


def add_pdfplumber_tables(pdf_path: Path, pages: list[PageResult]) -> list[str]:
    pdfplumber = import_optional("pdfplumber")
    if pdfplumber is None:
        return ["pdfplumber is not installed; skipped table extraction. Install with: pip install pdfplumber"]

    warnings: list[str] = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for index, page in enumerate(pdf.pages, start=1):
                if index > len(pages):
                    break
                try:
                    tables = page.extract_tables() or []
                    pages[index - 1].tables = tables
                    if not tables:
                        pages[index - 1].warnings.append("no tables detected")
                except Exception as exc:
                    pages[index - 1].warnings.append(f"table extraction failed: {exc}")
    except Exception as exc:
        warnings.append(f"pdfplumber failed to open PDF for table extraction: {exc}")
    return warnings


def choose_engine(engine: str) -> str:
    if engine != "auto":
        return engine
    if import_optional("fitz") is not None:
        return "pymupdf"
    if import_optional("pypdf") is not None:
        return "pypdf"
    raise RuntimeError("No supported PDF parser installed. Install pymupdf or pypdf.")


def page_to_dict(page: PageResult) -> dict[str, Any]:
    return {
        "page_number": page.page_number,
        "text": page.text,
        "tables": page.tables,
        "images": page.images,
        "warnings": page.warnings,
    }


def write_outputs(pdf_path: Path, out_dir: Path, metadata: dict[str, Any], pages: list[PageResult], warnings: list[str]) -> None:
    pages_dir, _ = ensure_out_dirs(out_dir)
    for page in pages:
        (pages_dir / f"page-{page.page_number:04d}.txt").write_text(page.text, encoding="utf-8")

    text_chunks = [f"\n\n=== Page {page.page_number} ===\n{page.text}" for page in pages]
    (out_dir / "document.txt").write_text("".join(text_chunks).strip() + "\n", encoding="utf-8")

    result = {
        "source": str(pdf_path),
        "metadata": metadata,
        "page_count": len(pages),
        "warnings": warnings,
        "pages": [page_to_dict(page) for page in pages],
    }
    (out_dir / "document.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Parse a PDF into page-aware JSON and text files.")
    parser.add_argument("pdf", type=Path, help="Input PDF path")
    parser.add_argument("--out", type=Path, default=Path("pdf_parse_output"), help="Output directory")
    parser.add_argument("--engine", choices=["auto", "pymupdf", "pypdf"], default="auto", help="Text extraction backend")
    parser.add_argument("--tables", action="store_true", help="Extract tables with pdfplumber when available")
    parser.add_argument("--images", action="store_true", help="Extract embedded images when using PyMuPDF")
    parser.add_argument("--render-pages", action="store_true", help="Render pages to PNG when using PyMuPDF")
    parser.add_argument("--dpi", type=int, default=200, help="DPI for rendered page images")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    pdf_path = args.pdf.expanduser().resolve()
    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path}", file=sys.stderr)
        return 2
    if pdf_path.suffix.lower() != ".pdf":
        print(f"Input does not look like a PDF: {pdf_path}", file=sys.stderr)
        return 2

    out_dir = args.out.expanduser().resolve()
    _, images_dir = ensure_out_dirs(out_dir)

    try:
        engine = choose_engine(args.engine)
        if engine == "pymupdf":
            metadata, pages, warnings = extract_with_pymupdf(
                pdf_path,
                include_images=args.images,
                render_pages=args.render_pages,
                images_dir=images_dir,
                dpi=args.dpi,
            )
        else:
            metadata, pages, warnings = extract_with_pypdf(pdf_path)

        if args.tables:
            warnings.extend(add_pdfplumber_tables(pdf_path, pages))

        write_outputs(pdf_path, out_dir, metadata, pages, warnings)
    except Exception as exc:
        print(f"PDF parsing failed: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote parsed PDF output to: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
