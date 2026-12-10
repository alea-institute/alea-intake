"""PDF text extraction using PyMuPDF (pymupdf).

Extracts text with structural elements (headings, paragraphs) and page numbers.
Runs synchronous PyMuPDF operations in a thread executor to avoid blocking.
"""

from __future__ import annotations

import asyncio
from pathlib import Path


def _extract_sync(
    file_path: Path, max_page_count: int | None = None
) -> tuple[str, list[dict], list[tuple[int, int, int]]]:
    """Synchronous PDF extraction using PyMuPDF.

    Classifies elements by font size: >= 16pt = heading, else paragraph.
    Preserves page boundaries and bounding box information.

    Returns:
        Full text, structural elements, and (page, start, end) evidence ranges.
    """
    import pymupdf

    doc = pymupdf.open(str(file_path))
    elements: list[dict] = []
    page_texts: list[str] = []
    page_ranges: list[tuple[int, int, int]] = []
    page_separator = "\n\n"
    page_start = 0

    try:
        page_count = len(doc)
        if max_page_count is not None and page_count > max_page_count:
            raise ValueError(f"PDF has {page_count} pages, exceeding the maximum of {max_page_count}")

        for page_num in range(page_count):
            page = doc[page_num]
            page_text = page.get_text()
            page_texts.append(page_text)
            page_end = page_start + len(page_text.rstrip())
            if page_end > page_start:
                page_ranges.append((page_num + 1, page_start, page_end))
            # Keep page whitespace and separators in subsequent offsets.
            page_start += len(page_text) + len(page_separator)

            # Get structured blocks for element classification
            blocks = page.get_text("dict")["blocks"]
            for block in blocks:
                # Only process text blocks (type 0), skip images (type 1)
                if block.get("type") != 0:
                    continue

                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        text = span.get("text", "").strip()
                        if not text:
                            continue

                        font_size = span.get("size", 12.0)
                        bbox = span.get("bbox", block.get("bbox", [0, 0, 0, 0]))

                        element_type = "heading" if font_size >= 16.0 else "paragraph"

                        elements.append({
                            "text": text,
                            "element_type": element_type,
                            "page": page_num + 1,  # 1-indexed
                            "bbox": list(bbox),
                            "font_size": font_size,
                        })
    finally:
        doc.close()

    return page_separator.join(page_texts), elements, page_ranges


async def extract_pdf_with_page_ranges(
    file_path: Path, *, max_page_count: int | None = None
) -> tuple[str, list[dict], list[tuple[int, int, int]]]:
    """Extract PDF text, elements, and one-based page ranges off the event loop."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, _extract_sync, file_path, max_page_count)


async def extract_pdf(file_path: Path, *, max_page_count: int | None = None) -> tuple[str, list[dict]]:
    """Extract text and structural elements from a PDF file.

    Runs synchronous PyMuPDF operations in a thread executor to avoid
    blocking the event loop.

    Args:
        file_path: Path to the PDF file.
        max_page_count: Maximum number of pages to accept, if provided.

    Returns:
        Tuple of (full_text, elements) where elements are dicts with
        text, element_type, page, bbox, and font_size keys.

    Raises:
        ValueError: If the PDF exceeds the page limit.
    """
    text, elements, _ = await extract_pdf_with_page_ranges(file_path, max_page_count=max_page_count)
    return text, elements
