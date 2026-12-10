"""PDF page-limit checks with real PDFs and in-process callers."""

import asyncio
from tempfile import SpooledTemporaryFile
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pymupdf
import pytest
from fastapi import FastAPI, Request, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.datastructures import Headers

from app.models.document import UploadedDocument
from app.models.intake import Message
from app.routers import intake
from app.services.document import document_service

PDF_MIME = "application/pdf"


def make_pdf(page_count: int) -> bytes:
    with pymupdf.open() as pdf:
        for page_number in range(1, page_count + 1):
            page = pdf.new_page()
            page.insert_text((72, 72), f"Page {page_number}", fontsize=20 if page_number == 1 else 12)
        return pdf.tobytes()


@pytest.fixture
async def pdf_settings(monkeypatch, tmp_path):
    settings = SimpleNamespace(
        intake_upload_dir=str(tmp_path),
        intake_max_file_size_mb=1,
        intake_max_page_count=2,
    )
    monkeypatch.setattr(document_service, "get_settings", lambda: settings)
    monkeypatch.setattr(intake, "get_settings", lambda: settings)

    async def run_inline(_executor, function, *args):
        return function(*args)

    monkeypatch.setattr(asyncio.get_running_loop(), "run_in_executor", run_inline)
    return settings


async def test_accepts_pdf_at_page_limit_and_preserves_source_pages(pdf_settings, tmp_path):
    path = tmp_path / "at-limit.pdf"
    path.write_bytes(make_pdf(pdf_settings.intake_max_page_count))

    result = await document_service.DocumentService().process_document(path, PDF_MIME, message_id=17)

    assert result.source_type == "document"
    assert result.text == "Page 1\n\n\nPage 2\n"
    assert [(element.text, element.element_type, element.page) for element in result.elements] == [
        ("Page 1", "heading", 1),
        ("Page 2", "paragraph", 2),
    ]
    assert [
        (span.source_message_id, span.source_page, result.text[span.start_char:span.end_char])
        for span in result.source_spans
    ] == [(17, 1, "Page 1"), (17, 2, "Page 2")]


async def test_rejects_pdf_over_page_limit_before_loading_any_page(pdf_settings, tmp_path, monkeypatch):
    path = tmp_path / "over-limit.pdf"
    path.write_bytes(make_pdf(3))
    load_page = pymupdf.Document.load_page
    loaded_pages = []

    def record_page_load(pdf, page_number):
        loaded_pages.append(page_number)
        return load_page(pdf, page_number)

    monkeypatch.setattr(pymupdf.Document, "load_page", record_page_load)

    with pytest.raises(ValueError, match=r"3 pages.*maximum.*2"):
        await document_service.DocumentService().process_document(path, PDF_MIME, message_id=17)

    assert loaded_pages == []


async def test_intake_records_failed_extraction_without_extracted_text(pdf_settings, monkeypatch):
    message = Message(id=17, sequence_number=1)
    store_message = AsyncMock(return_value=message)
    monkeypatch.setattr(intake, "IntakeSessionService", lambda _session: SimpleNamespace(store_message=store_message))
    monkeypatch.setattr(intake, "_lookup_session_practice_area_id", AsyncMock(return_value=None))
    generate_response = AsyncMock(return_value="Please describe the document.")
    monkeypatch.setattr(
        intake,
        "ConversationService",
        lambda **_kwargs: SimpleNamespace(generate_response=generate_response),
    )
    notify = AsyncMock()
    monkeypatch.setattr(intake.manager, "send_to_session", notify)

    db_session = Mock(spec=AsyncSession)
    flushed_statuses = []

    async def flush():
        uploaded_document = db_session.add.call_args_list[0].args[0]
        uploaded_document.id = 23
        flushed_statuses.append(uploaded_document.extraction_status)

    db_session.flush.side_effect = flush
    request = Request({"type": "http", "app": FastAPI(), "state": {"tenant_slug": "test-org"}})
    with SpooledTemporaryFile(max_size=1024 * 1024) as stream:
        stream.write(make_pdf(3))
        stream.seek(0)
        file = UploadFile(stream, filename="over-limit.pdf", headers=Headers({"Content-Type": PDF_MIME}))
        response = await intake.document_upload(
            5, request, file, session_id=8, party_id=None, current_user=None, db_session=db_session,
        )

    assert response["extraction_status"] == "failed"
    assert flushed_statuses == ["pending", "failed"]
    db_session.add.assert_called_once()
    uploaded_document = db_session.add.call_args.args[0]
    assert isinstance(uploaded_document, UploadedDocument)
    assert uploaded_document.extraction_status == "failed"
    assert message.normalized_text is None
    assert store_message.await_args_list[0].kwargs["content"] == "over-limit.pdf"
    generate_response.assert_awaited_once()
    notify.assert_awaited_once_with(8, {
        "type": "document_ready",
        "message_id": 17,
        "document_id": 23,
        "extraction_status": "failed",
        "text_preview": "",
    })
