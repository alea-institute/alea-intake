"""Regression coverage for top-level DOCX block extraction."""

from pathlib import Path

from docx import Document

from app.services.document.extractors.docx_extractor import _extract_sync


def test_extract_docx_preserves_body_block_order(tmp_path: Path) -> None:
    document = Document()
    document.add_heading("Payment terms", level=2)
    document.add_paragraph("The first payment is shown below.")

    schedule = document.add_table(rows=2, cols=2)
    schedule.cell(0, 0).text = " Date "
    schedule.cell(0, 1).text = "Amount"
    schedule.cell(1, 0).text = "January 5"
    schedule.cell(1, 1).text = "$100"

    document.add_paragraph("   ")
    document.add_table(rows=1, cols=2)
    document.add_paragraph("Use the reference below when paying.")

    reference = document.add_table(rows=1, cols=2)
    reference.cell(0, 0).text = "Reference"
    reference.cell(0, 1).text = "A123"

    path = tmp_path / "payment-terms.docx"
    document.save(path)

    text, elements = _extract_sync(path)

    assert text == (
        "Payment terms\n\n"
        "The first payment is shown below.\n\n"
        "Date\tAmount\nJanuary 5\t$100\n\n"
        "Use the reference below when paying.\n\n"
        "Reference\tA123"
    )
    assert elements == [
        {"text": "Payment terms", "element_type": "heading", "heading_level": 2},
        {"text": "The first payment is shown below.", "element_type": "paragraph"},
        {"text": "Date\tAmount\nJanuary 5\t$100", "element_type": "table"},
        {"text": "Use the reference below when paying.", "element_type": "paragraph"},
        {"text": "Reference\tA123", "element_type": "table"},
    ]
