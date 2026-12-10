"""Verify PDF evidence against the text returned by the document service."""

import asyncio
from types import SimpleNamespace

import pymupdf

from app.services.document import document_service


async def test_pdf_source_spans_select_the_text_of_each_original_page(tmp_path, monkeypatch):
    path = tmp_path / "evidence.pdf"
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        x, y = 72, 72
        for text, font in [("Header ", "hebo"), ("body ", "helv"), ("Header", "hebo")]:
            page.insert_text((x, y), text, fontname=font, fontsize=12)
            x += pymupdf.get_text_length(text, fontname=font, fontsize=12)
        pdf.new_page()
        image_page = pdf.new_page()
        image = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 2, 2), False)
        image.clear_with(128)
        image_page.insert_image(pymupdf.Rect(72, 72, 82, 82), pixmap=image)
        pdf.new_page().insert_text((72, 72), "Later evidence")
        pdf.save(path)

    settings = SimpleNamespace(
        intake_upload_dir=str(tmp_path),
        intake_max_file_size_mb=1,
        intake_max_page_count=4,
    )
    monkeypatch.setattr(document_service, "get_settings", lambda: settings)

    async def run_inline(_executor, callback, *args):
        return callback(*args)

    monkeypatch.setattr(asyncio.get_running_loop(), "run_in_executor", run_inline)
    result = await document_service.DocumentService().process_document(
        path, "application/pdf", message_id=42, party_id=7
    )

    assert (result.source_type, result.source_id, result.party_id) == ("document", "42", 7)
    assert result.text == "Header body Header\n\n\n\n\n\n\nLater evidence\n"
    assert [(element.text, element.page) for element in result.elements] == [
        ("Header", 1),
        ("body", 1),
        ("Header", 1),
        ("Later evidence", 4),
    ]
    assert [
        (span.start_char, span.end_char, span.source_message_id, span.source_page)
        for span in result.source_spans
    ] == [(0, 18, 42, 1), (25, 39, 42, 4)]
    assert [result.text[span.start_char:span.end_char] for span in result.source_spans] == [
        "Header body Header",
        "Later evidence",
    ]
