---
title: Tie ALEA Intake PDF evidence to source pages - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Tie ALEA Intake PDF evidence to source pages - Plan

## Goal Capsule

**Objective.** Every PDF evidence span selects the text from its original page in the returned document. The worker verifies and commits the fix locally for orchestrator review.

## Product Contract

### Summary

Record character offsets as the extractor assembles the document from page text.

### Problem Frame

At `origin/master` (`4830b61`), the PDF extractor returns raw page text and strips whitespace from structural spans separately. The service reconstructs page text from those spans. When reconstruction fails, its fallback can match a repeated page footer at the start of the page.

### Requirements

- R1. Each text-bearing page produces one span with the original message ID, one-based page ID, and exact half-open bounds within the returned text. Blank and image-only pages retain their position in the document and produce no evidence span.
- R2. Preserve the extractor's public `(text, elements)` return contract, the service response fields, and the configured PDF page cap.

## Planning Contract

- KTD1. Compute ranges from the same page strings and separator used to build the PDF text. Exclude trailing page whitespace from evidence while counting it and separators toward later offsets, consistent with the page-limit regression's existing evidence slices.
- KTD2. Return ranges through a PDF-specific extraction entry point, with the public extractor delegating to the same implementation. Convert ranges to `SourceSpan` in the document service and retain the existing path for DOCX and OCR.

## Implementation Units

### U1. Compute and verify PDF ranges

Covers R1 and R2 through KTD1 and KTD2. Start with a failing service regression in `backend/tests/test_pdf_source_spans.py` and run the extraction callback inline. Use a PDF with a repeated word at the start and end of a mixed-style line, blank and image-only pages, and a later page with distinct text. Check the full text, exact evidence slices and bounds, and message and page IDs.

Implement in `backend/app/services/document/extractors/pdf_extractor.py` and `backend/app/services/document/document_service.py`. Run the existing PDF page-limit tests to check acceptance and rejection at the configured cap.

## Verification Contract

Run the focused `pytest --noconftest tests/test_pdf_source_spans.py` gate using the installed backend interpreter and cached PyMuPDF. Run the backend `pytest`, frontend `pnpm test:run`, and frontend `pnpm build` gates from `CONTRIBUTING.md` before each commit. Reproduce failures on the base and record any host-only checks.

## Definition of Done

The focused regression passes, local gate results and base comparisons are recorded, and the plan and implementation are committed locally.
