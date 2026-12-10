---
title: Preserve ALEA Intake DOCX body order - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Preserve ALEA Intake DOCX body order - Plan

## Goal Capsule

Keep narrative and table context together when ALEA Intake extracts a DOCX. Deliver one focused change for orchestrator review.

## Product Contract

### Problem Frame

The extractor on `origin/master` emits all paragraphs before the tables. Text written after a table can appear above it, and the structural elements repeat that order.

### Requirements

- R1. Return top-level paragraphs and tables in document order in both the normalized text and the structural elements.
- R2. Preserve heading levels, tab-separated columns, newline-separated rows, double newlines between blocks, and omission of blank paragraphs and tables.
- R3. Keep the public async wrapper on its existing executor.

## Planning Contract

- KTD1. Walk the top-level body with python-docx's `iter_inner_content()` and apply the existing paragraph and table formatting to each block as it arrives.
- KTD2. Exercise the synchronous extraction boundary directly so the regression can run without an executor or OCR.

## Implementation Units

### U1. Preserve the order of mixed DOCX blocks

Covers R1–R3 through KTD1 and KTD2. Start with a failing test in `backend/tests/test_docx_block_order.py`. Build a document in memory with a level-two heading, a paragraph, a two-row table, a second paragraph, and a second table. Include a whitespace-only paragraph and a blank table. Save the fixture to a temporary path and assert the exact text and ordered element dictionaries.

Implement the single body walk in `backend/app/services/document/extractors/docx_extractor.py`.

## Verification Contract

Run the focused synchronous test with the installed backend interpreter and cached PyMuPDF. Run backend `pytest`, frontend `pnpm test:run`, and frontend `pnpm build` from `CONTRIBUTING.md` before committing. Compare local failures with the base. Record the browser command for the host.

## Definition of Done

The focused test fails on the original extractor and passes with the fix. The plan and tested change are committed locally, and the worker report records gate results and any host verification still needed.
