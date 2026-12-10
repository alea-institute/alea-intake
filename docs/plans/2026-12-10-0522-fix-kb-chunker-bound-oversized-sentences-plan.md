---
title: Bound oversized knowledge base sentences - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Bound oversized knowledge base sentences - Plan

## Goal Capsule

**Objective.** Callers can set a token budget for knowledge base chunks and recover their content tokens in order after removing overlap.

**Means.** Slice oversized sentences using the caller's budget (KTD1).

**Execution.** Follow the worker brief and repository guidance. Stop if master already contains the fix. Deliver local commits for the orchestrator to review.

## Product Contract

### Summary

Respect the base token budget for every chunk, including paragraphs with long sentences or no punctuation.

### Problem Frame

An oversized sentence can bypass the chunk limit. The current fallback only handles single-sentence paragraphs over 100 tokens and slices at a fixed size.

### Requirements

- R1. Keep each chunk within `max_tokens` before overlap and within `max_tokens + overlap` after overlap.
- R2. Preserve token order and keep paragraphs and sentences intact wherever they fit.

## Planning Contract

### Key Technical Decisions

- KTD1. Keep the existing paragraph and sentence grouping, and split each oversized sentence into budget-sized token slices before grouping. Reuse the existing whitespace tokenizer and apply overlap after grouping.

### Assumptions

- A nonempty input needs a positive token budget. The existing application callers request 500 tokens.

## Implementation Units

### U1. Slice oversized sentences before grouping

**Goal.** Enforce the requested size on both punctuated and unpunctuated text.

**Requirements.** R1–R2.

**Files.** `backend/tests/test_knowledge_base.py` and `backend/app/services/knowledge_base/chunker.py`.

**Approach.** Follow KTD1 and keep the existing heading metadata and overlap path.

**Execution note.** Run the new cases against the base implementation before editing the chunker.

**Test scenarios**

- An oversized sentence followed by a short one stays in order with a five-token budget. The short sentence stays intact.
- Unpunctuated text below the old 100-token threshold splits at the requested budget.
- Both cases run with zero and positive overlap. Verify the repeated prefix, original token order, and chunk sizes.

**Verification.** Existing chunk tests and the new regression cases pass together.

## Verification Contract

Run `python -m pytest --noconftest -o asyncio_mode=auto tests/test_knowledge_base.py -k Chunk` from `backend/` with the supplied interpreter and cached PyMuPDF. Use the worker's focused-test scope and record the broader gates from `CONTRIBUTING.md` for the orchestrator.

## Definition of Done

The new cases fail on the base and pass with the fix. Commit the plan and the regression-tested fix, and leave the untracked worker report with gate results and host commands.
