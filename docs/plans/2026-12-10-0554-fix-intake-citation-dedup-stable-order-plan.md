---
title: Preserve citation order during deduplication - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Preserve citation order during deduplication - Plan

## Goal Capsule

Keep citations in source order when deduplicating research results. The worker implements, runs the focused tests, and commits locally. The orchestrator owns the broader gates and delivery.

## Product Contract

### Summary

Emit one result per recognized citation at its first occurrence and retain every unparseable result in sequence.

### Problem Frame

`CitationNormalizer.deduplicate_results()` appends unparseable citations after all recognized groups, which breaks its documented order for mixed results.

### Requirements

- R1. Preserve the order of first occurrence across recognized groups and individual unparseable results, including repeated unparseable text.
- R2. Keep the highest-scoring member of each recognized group at the group's first position. Keep the earlier member on a tie.

## Planning Contract

### Key Technical Decisions

- KTD1. Store output positions by normalized citation and write higher-scoring results into those positions. One ordered output list naturally preserves unparseable entries. Retain the existing score fallback and strict comparison.

## Implementation Units

### U1. Keep citation results in sequence

- **Requirements** R1 and R2.
- **Files** `backend/tests/test_citation_normalizer.py` and `backend/app/services/research/citation_normalizer.py`.
- **Execution note** Demonstrate the regression against the base implementation before editing the normalizer.
- **Test scenarios** Interleave two entries with identical unparseable citation text and two recognized groups. A higher-scoring duplicate replaces the first group member at its original position. A later equal-scoring duplicate leaves the earlier group member in place. Assert the entire ordered result.
- **Verification** The interleaving assertion fails against the base implementation and the focused module passes with the fix.

## Verification Contract

Run the focused citation normalizer pytest module with the installed backend interpreter and cached PyMuPDF. The orchestrator runs the broader backend and frontend gates from `CONTRIBUTING.md` and Playwright on the host.

## Definition of Done

The regression and focused suite pass, and the plan, test, and fix are committed locally. The untracked worker report includes test results and pending host gates.
