---
title: Honor Explicit Jurisdiction in Deadline Matching - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Honor Explicit Jurisdiction in Deadline Matching - Plan

## Goal Capsule

- **Objective** Ensure a detected event's stated jurisdiction governs whether Minnesota deadline rules apply.
- **Means** Resolve the jurisdiction inside the Minnesota predicate and match complete tokens (KTD1).
- **Authority** The worker task and repository guidance govern scope. The deadline engine defines the existing precedence and hedge behavior.
- **Delivery** One fix with synthetic tests and a lightweight plan on the assigned branch. The worker verifies and commits locally. The orchestrator owns delivery.
- **Stop condition** Stop if the base already contains the fix or the wrapper issues a stop request.

## Product Contract

### Problem Frame

The engine documents that the event hint wins, but the Minnesota predicate searches both inputs together. This can attach a Minnesota rule and citation to a Wisconsin event or interpret part of another word as a jurisdiction.

### Requirements

- R1. Use the explicit event jurisdiction when present and use the matter jurisdiction when the hint is absent.
- R2. Recognize `Minnesota` and `MN` case-insensitively at token boundaries, including in longer jurisdiction labels.
- R3. Preserve the detected-and-hedged result when no rule matches. Preserve rule definitions, citations, ordering, and calculations.

## Planning Contract

- KTD1. **Use the engine's precedence in the predicate**. Match the selected text with word boundaries. Keep selection inside `_is_mn` as documented by `find_rule`.
- **Sources** `backend/app/services/deadline/engine.py`, `backend/app/services/deadline/rules.py`, and the existing family-response and passthrough tests.

## Implementation Units

### U1. Apply jurisdiction precedence

- **Requirements** R1–R3.
- **Files** `backend/tests/test_deadline_engine.py` and `backend/app/services/deadline/rules.py`.
- **Execution note** Add synthetic regression tests first and confirm the expected failures before editing the predicate.
- **Test scenarios** Use dated custody-service events with Wisconsin over Minnesota and Minnesota over Wisconsin, an absent event hint with and without Minnesota matter context, labels containing `Minnesota` or `MN` as complete tokens, and labels with those strings inside larger words. Assert the existing rule and date on matches. Assert the detected event, generic hedge, and absent computation and citation when unmatched.
- **Verification** Run both the engine and domain-rule suites.

## Verification Contract

From `backend/`, run `python -m pytest tests/test_deadline_engine.py tests/test_domain_deadline_rules.py` and the full `python -m pytest` with the installed interpreter. From `frontend/`, run `pnpm test:run` and `pnpm build` offline using the installed dependencies read-only. Compare any broad failures on the base. Browser runs belong on the host.

## Definition of Done

The targeted tests pass and broad checks have counts and exit codes. Record any confirmed base failures and pending host checks in the worker report. Commit only the plan, predicate, and synthetic tests. Remove any temporary dependency links.
