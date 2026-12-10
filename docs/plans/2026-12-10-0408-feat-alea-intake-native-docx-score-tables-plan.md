---
title: Export intake score tables as native DOCX tables - Plan
type: feat
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Export intake score tables as native DOCX tables - Plan

## Goal Capsule

Intake staff can read and edit triage scores as Word table cells in their exported reports.

## Product Contract

### Problem Frame

`backend/app/services/output/templates/triage_report.md.j2` emits a Factor/Score Markdown table. The DOCX adapter currently writes its source lines as paragraphs.

### Requirements

- R1. Export Markdown report tables as native DOCX tables with the header and data rows in source order.
- R2. Preserve the existing rendering and order of surrounding paragraphs, headings, and lists.
- R3. Keep an escaped pipe inside its cell and preserve ordinary prose containing a pipe as a paragraph.

## Planning Contract

- KTD1. Use the table rule in the installed Markdown-it parser, following `backend/app/services/output/export/pdf_adapter.py`. Use the parsed table blocks' line spans to insert tables in the adapter's existing body loop.
- KTD2. Convert parsed rows to python-docx cells and reuse the adapter's existing inline formatting for cell text.

## Implementation Units

### U1. Render score table blocks in the DOCX body

Covers R1–R3 and implements KTD1–KTD2 in `backend/app/services/output/export/docx_adapter.py`.

**Execution note**. Start in `backend/tests/test_output_export.py`. Export synthetic report Markdown and reopen the bytes with python-docx. Check the Factor/Score header, score cells including an escaped pipe in one factor, and the table's position between adjacent paragraphs. Check the surrounding heading, bullet, and numbered list styles. A standalone prose line containing a pipe should remain a paragraph.

## Verification Contract

From `backend/`, run the focused DOCX tests with the installed backend interpreter and cached PyMuPDF specified for the worker. Compare failures with the base. The orchestrator runs the full suite documented in `CONTRIBUTING.md`.

## Definition of Done

The native-table regression fails against the base adapter and passes after implementation. All focused DOCX tests pass, and the plan and implementation are committed locally.
