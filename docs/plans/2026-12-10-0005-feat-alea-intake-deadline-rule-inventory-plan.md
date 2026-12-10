---
title: Publish the Deadline Rule Inventory - Plan
type: feat
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Publish the Deadline Rule Inventory - Plan

## Goal Capsule

- **Objective** Give maintainers a reproducible view of the rule metadata configured in the deadline engine for mandate `alea-3`.
- **Means** Project the deadline registry into a local JSON report.
- **Delivery** Commit the plan, report module, and regression tests on the assigned branch. The orchestrator owns delivery.

## Product Contract

### Problem Frame

The registry stores jurisdiction, domain, and citation metadata alongside the date rules. Maintainers need an inventory they can compare across revisions and use to spot jurisdictions with no scoped rules.

### Requirements

- R1. Report every registered rule's stable ID, configured jurisdiction, domain scope, and citation presence.
- R2. Give jurisdiction-agnostic rules their own list. If a requested jurisdiction has no scoped rules, emit an explicit empty list for that jurisdiction.
- R3. Provide deterministic JSON through `python -m app.services.deadline.coverage` using the registry alone. Keep deadline matching and calculation outside the report.

## Planning Contract

- KTD1. Use `DeadlineRule` and `RULES` from `backend/app/services/deadline/rules.py`. Copy configured values without calling predicates or calculators. Represent a domain-agnostic scope as JSON `null`, sort domain lists, and count a citation as present when it contains non-whitespace text.
- KTD2. Use a `jurisdictions` mapping and a `jurisdiction_agnostic` list. The optional `--jurisdiction` flag selects one exact registry code while retaining the agnostic list. Sort jurisdiction keys and rule IDs for diffable output.

## Implementation Units

### U1. Add the offline inventory and CLI

- **Requirements** R1–R3.
- **Files** `backend/tests/test_deadline_coverage.py` and `backend/app/services/deadline/coverage.py`.
- **Execution note** Add regression tests and confirm they fail before writing the module.
- **Approach** Implement a report function accepting an iterable of rules. Pass the current registry at the module entry point and emit indented JSON on stdout.
- **Test scenarios**
  - Give the function a mixed input with multiple scoped jurisdictions, an agnostic rule, an unrestricted domain scope, and a blank citation. Assert grouped metadata and ensure callbacks never run.
  - Request a missing jurisdiction and assert an explicit empty scoped list alongside the agnostic rules.
  - Compare real registry output across input orders, verify sorted reported IDs account for all rules, and parse the JSON from the module entry point.

## Verification Contract

Run the three deadline test files and the full backend pytest suite offline with the installed interpreter. Run the frontend unit suite and build with the installed dependencies, and compare any failures with the base. Run browser verification on the host.

## Definition of Done

The JSON report and targeted tests pass. Record full-suite counts and exit codes, base comparisons, and any pending host gates in the worker report.
