---
title: Keep insight scores stable across repeated rankings - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Keep insight scores stable across repeated rankings - Plan

## Goal Capsule

Repeated rankings of the same search results produce consistent scores and order. Demote insights on fresh result records (KTD1). The worker runs focused verification and commits locally. The orchestrator owns full-suite verification and delivery.

## Product Contract

### Summary

Insight scores reflect one application of the D-08 demotion on each ranking call.

### Problem Frame

`InsightsService.rank_results` halves the caller's insight scores in place. Ranking the same records twice halves those scores again, including the scores visible through the first returned list.

### Requirements

- R1. Every ranking puts primary authorities first and sorts each group by descending score, preserving input order for ties.
- R2. Each insight score reflects one demotion from its input score. Repeated calls leave every input field and list position intact.

## Planning Contract

### Key Technical Decisions

- KTD1. Use the dataclass replacement operation to create each demoted insight record with its existing metadata. Retain the two stable sorts and the current factor so the change is confined to how the output score is applied.

## Implementation Units

### U1. Keep ranking inputs intact

- **Requirements** R1 and R2
- **Dependencies** Existing mock session and retriever fixtures
- **Files** `backend/tests/test_insights_service.py`, `backend/app/services/research/insights_service.py`
- **Approach** Confirm the regression against the base ranker before changing how scores are applied. Keep the existing group-order test.
- **Test scenarios** Rank an interleaved list twice with distinct scores and ties in both groups. Verify output order and scores on both calls, preservation of the first output after reranking, and equality of the input with a snapshot of its original fields.
- **Verification** The new regression fails against the base implementation and passes alongside the existing insight service tests after the fix.

## Verification Contract

Run the focused insight service pytest module with the installed backend interpreter and mocked session. The orchestrator runs the documented backend and frontend suites.

## Definition of Done

The regression and existing focused tests pass. The plan, regression, and fix are committed locally, and the worker report records the test evidence and pending host checks.
