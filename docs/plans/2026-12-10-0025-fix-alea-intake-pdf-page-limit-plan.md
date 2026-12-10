---
title: Enforce the ALEA Intake PDF page limit - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Enforce the ALEA Intake PDF page limit - Plan

## Goal Capsule

ALEA Intake accepts PDFs through the configured page limit and records a failed extraction for longer uploads. The worker implements and verifies the change locally. The orchestrator owns delivery.

## Product Contract

### Problem Frame

On the verified base `f3cc06c`, `DocumentService` reads the page cap but calls the extractor with only a path. The PDF extractor reads text from every page.

### Requirements

- R1. Reject PDFs above the configured cap before loading any page for extraction.
- R2. Preserve the accepted PDF's text, structural elements, and one-based source page numbers.
- R3. Record an over-limit intake upload as a failed extraction with no extracted text persisted.

## Planning Contract

- KTD1. Pass the cap only on the PDF route. Keep the extractor's path-only call valid for its existing callers.
- KTD2. Compare the document's page count inside the extractor's existing close-on-exit block. Raise a `ValueError` with the actual and maximum counts, which the upload handler's existing failure path records.

## Implementation Units

### U1. Enforce and verify the PDF cap

Covers R1–R3. Start with failing regression tests in `backend/tests/test_pdf_page_limit.py`, then update `backend/app/services/document/document_service.py` and `backend/app/services/document/extractors/pdf_extractor.py`.

- Generate a two-page PDF at a limit of two and assert accepted text, elements, and source spans through the real service.
- Generate a three-page PDF at a limit of two and use a page-access spy to verify rejection before any page loads.
- Call `document_upload` in process with that over-limit PDF, isolated settings, a synchronous executor double, persistence doubles, and a stubbed conversation follow-up. Verify the failed record and absence of extracted text or a preview.

## Verification Contract

Run `pytest --noconftest tests/test_pdf_page_limit.py` from `backend` with the installed interpreter and local PyMuPDF package. Run the documented backend `pytest`, frontend `pnpm test:run`, and frontend `pnpm build` gates before each commit and reproduce any failures on the base.

## Definition of Done

The regression gate passes, broader verification results are recorded, and the plan and implementation are committed locally.
