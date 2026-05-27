# PDF Parsing Library Selection

## Backend Choice

Use one parser backend per job when possible, then add fallbacks only for pages that need them.

| Need | Prefer | Notes |
| --- | --- | --- |
| Fast text and metadata | PyMuPDF (`fitz`) | Good default for digital PDFs, page coordinates, links, images, and rendering. |
| Tables or layout-sensitive text | `pdfplumber` | Best first stop for table extraction and word/character geometry. |
| Simple page count/metadata | `pypdf` | Lightweight, pure Python, useful for low-dependency workflows. |
| Scanned pages | OCR after rendering | Use PyMuPDF/Pillow to render, then available OCR tooling such as Tesseract or cloud OCR if permitted. |
| Embedded image extraction | PyMuPDF | Extract XObjects and keep page provenance. |
| Forms/annotations | `pypdf` or PyMuPDF | Confirm field names and values separately from visible page text. |

## Output Schema

Prefer a stable JSON shape:

```json
{
  "source": "input.pdf",
  "metadata": {},
  "page_count": 3,
  "warnings": [],
  "pages": [
    {
      "page_number": 1,
      "text": "Page text...",
      "tables": [],
      "images": [],
      "warnings": []
    }
  ]
}
```

Keep file paths relative to the output directory. Keep page numbers 1-based.

## Validation Checklist

- Page count matches the source PDF.
- Every page has a record, even if extraction produced empty text.
- Extracted text is not dominated by repeated headers/footers unless the user wants raw text.
- Tables preserve row and column counts on sampled pages.
- OCR outputs include language and dependency assumptions.
- Metadata extraction failures are warnings, not fatal errors, unless metadata is the requested deliverable.

## Library/API Design Notes

For a reusable PDF parsing library, expose:

- `parse(path, options) -> DocumentResult`
- `parse_page(path, page_number, options) -> PageResult`
- `extract_tables(path, pages=None, options=None) -> list[TableResult]`
- `render_page(path, page_number, dpi=200) -> image`
- `detect_pdf_type(path) -> {"digital" | "scanned" | "mixed" | "encrypted" | "unknown"}`

Design parser options around output needs, not backend names:

- `include_tables`
- `include_images`
- `include_coordinates`
- `ocr`
- `ocr_language`
- `page_range`
- `normalize_whitespace`

Make backends swappable internally so callers do not need to learn every PDF library.
