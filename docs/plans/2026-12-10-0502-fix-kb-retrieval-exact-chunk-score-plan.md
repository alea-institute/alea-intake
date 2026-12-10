---
title: Keep knowledge base scores tied to their chunks - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Keep knowledge base scores tied to their chunks - Plan

## Goal Capsule

**Objective.** Knowledge base search results carry their own similarity scores and include only chunks matched by vector search.

**Means.** Match fetched chunks by their vector hit identifiers (KTD1).

**Execution.** Follow the worker brief and repository guidance. Stop if the fix is already on master. Deliver one local change for orchestrator review.

## Product Contract

### Summary

Use each chunk's own vector score when building knowledge base search results.

### Problem Frame

The organization-scoped lookup can return chunks beyond the vector candidates. The retriever gives both unmatched chunks and zero-score hits the first vector hit's score.

### Requirements

- R1. Keep a matched score of zero.
- R2. Exclude database rows with no vector hit before ontology boosting and result limiting.
- R3. Apply the existing FOLIO boost, descending sort, and result limit to matched chunks.

## Planning Contract

### Key Technical Decisions

- KTD1. Join in `KBRetriever.search` using the existing `chunk:<id>` keys. Distinguish a missing key from a valid score of zero. The existing organization and active-document filters still define which rows are eligible.

## Implementation Units

### U1. Match each result to its vector hit

**Goal.** Return the correct matched chunks and scores regardless of database order.

**Requirements.** R1–R3.

**Files.** `backend/tests/test_knowledge_base.py` and `backend/app/services/knowledge_base/retriever.py`. The retriever tests exercise the join and ranking with synthetic vector hits and database rows.

**Approach.** Follow KTD1 at the start of the row loop. Use the existing mocked embedding search and database result fixtures.

**Execution note.** Run the new regression cases against the base retriever before editing it.

**Test scenarios**

- Fetch an unmatched row and a zero-score match before a positive match. With room for both matches, assert the exact chunks in ranked order and their scores.
- Give the unmatched row and positive match overlapping FOLIO IRIs. With a one-result limit, assert the positive match wins with its boosted score.

**Verification.** Existing retriever tests and the new cases pass together.

## Verification Contract

Use the supplied offline backend environment for the focused retriever tests. Record baseline and fixed results. Hand the broader checks documented in `CONTRIBUTING.md` to the orchestrator.

## Definition of Done

Confirm the regression fails on the base and passes with the fix. Commit the plan and the focused code change with its tests. Leave the untracked worker report with the gate results and remove temporary worktree files.
