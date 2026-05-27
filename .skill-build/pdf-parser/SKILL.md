---
name: pdf-parser
description: Parse, inspect, and extract content from PDF files. Use when Codex needs to work with PDFs for text extraction, page-level JSON, tables, metadata, embedded images, scanned/OCR-heavy documents, academic papers, reports, contracts, invoices, or building/using a PDF parsing pipeline or library.
---

# PDF Parser

## Core Workflow

1. Inspect the request and PDF type first: text extraction, tables, metadata, page images, OCR, citations, or structured JSON.
2. Check whether the PDF is digital text, scanned pages, encrypted, form-based, or layout-heavy. Do not assume one parser is enough for all pages.
3. Prefer the smallest reliable parser stack:
   - Use PyMuPDF (`fitz`) for fast text, metadata, page images, coordinates, and rendering.
   - Use `pdfplumber` for tables and layout-sensitive text.
   - Use `pypdf` for simple metadata, page count, and low-dependency text extraction.
   - Use OCR only when sampled pages contain little or no extractable text.
4. Preserve page numbers in every extracted result unless the user explicitly asks for plain concatenated text.
5. Validate output by sampling early, middle, and late pages. Flag empty pages, extraction failures, table ambiguity, and likely OCR misses.

Read `references/library-selection.md` when choosing libraries, debugging extraction quality, or designing a PDF parsing library/API.

## Script

Use `scripts/parse_pdf.py` for repeatable baseline extraction:

```bash
python scripts/parse_pdf.py input.pdf --out output_dir --engine auto --tables
```

Outputs:

- `document.json`: metadata, page count, extraction warnings, per-page text, optional tables, optional image references.
- `document.txt`: page-delimited text.
- `pages/page-0001.txt`: one text file per page.
- `images/`: rendered page images or extracted embedded images when requested.

If optional parser dependencies are missing, install the narrowest needed package for the task instead of adding a broad dependency bundle.

## Quality Rules

- Keep extracted text page-addressable for citations and review.
- For academic papers, preserve section headings, references, equations placeholders, figure/table captions, and page numbers when possible.
- For tables, return structured rows and include parser confidence notes when cells are merged, wrapped, or visually ambiguous.
- For scanned PDFs, report OCR language assumptions and low-confidence pages.
- Never silently drop pages. If a page has no text, include an empty page record with a warning.

## Common Requests

- "Extract clean text from this PDF" -> run the script with `--engine auto`, inspect warnings, and deliver page-aware text or a cleaned text file.
- "Parse tables from this report" -> use `--tables`; if results are poor, switch to `pdfplumber` and inspect `references/library-selection.md`.
- "Build a PDF parsing library" -> use the reference file to define parser backends, output schema, validation, and tests.
- "This PDF is scanned" -> render page images and use OCR tooling available in the environment; document any missing OCR dependency.
