---
title: Keep same-named intake uploads readable - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Keep same-named intake uploads readable - Plan

## Goal Capsule

Intake staff can retrieve each submitted document's original bytes when several uploads share a filename. The worker delivers a tested local change for orchestrator review.

## Product Contract

### Problem Frame

`DocumentService.save_upload` on `master` writes to one path per intake and filename. A second upload with the same name replaces the bytes referenced by the first record.

### Requirements

- R1. Store each accepted upload at a unique file path under the existing organization and intake directory.
- R2. Keep the original display filename on the document record and use the path returned by the save operation for extraction.
- R3. Reject input over the existing size limit before writing to storage.

## Planning Contract

- KTD1. Allocate the file exclusively with a generated name inside the intake directory. Keep creation and writing on the existing executor and return the path after the file closes.
- KTD2. Keep the router's existing data flow in `backend/app/routers/intake.py`. It records `original_filename` separately and already passes the returned path to the extractor.
- KTD3. Exercise actual writes through a two-thread executor in the regression tests. Poll for completion with a short event-loop timer so sandboxed test runs can receive the result.

## Implementation Units

### U1. Give each upload an independent storage path

Covers R1–R3. Start with `backend/tests/test_upload_storage.py`, patched service settings, and temporary storage. Save different payloads as `intake.pdf` in the same intake, first in sequence and then in concurrent calls. In each case, assert both paths are distinct, live under the intended intake directory, and still contain their respective bytes. Confirm a payload one byte over the configured limit raises before creating storage.

After confirming the collision on the base, implement file allocation and writing in `backend/app/services/document/document_service.py`. Existing records continue to reference their stored paths.

## Verification Contract

Run `python -m pytest -q -p no:cacheprovider --noconftest tests/test_upload_storage.py` from `backend/` with the installed backend interpreter and cached PyMuPDF. Before each commit, run the documented backend `pytest`, frontend `pnpm test:run`, and frontend `pnpm build` gates as far as the offline worker permits. Compare failures with the base and give the orchestrator the Playwright command for host verification.

## Definition of Done

The collision tests fail on the base and pass with the fix. The size-limit regression test passes in both cases. The plan and fix are committed locally, and the worker report records the gate results and host verification still needed.
