---
title: Isolate malformed citation adapter responses - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Isolate malformed citation adapter responses - Plan

## Goal Capsule

Return usable citation evidence when one of the sources responds with malformed data. The worker delivers a local commit and focused test evidence. The orchestrator owns the broader verification and delivery.

## Product Contract

### Summary

Keep independent adapter responses isolated through citation verification.

### Problem Frame

`CitationVerifier._query_all_sources()` accepts response dictionaries without validating their contents. A truthy string in `metadata` reaches `dict.update()` in `_aggregate_results()` and raises, so `verify()` loses the healthy adapter's evidence too.

### Requirements

- R1. Treat malformed adapter responses as failed sources before their metadata or verification status contributes to the result.
- R2. Return the healthy source's metadata and the existing confidence of `0.7` when it is the only source that verifies the citation.

## Planning Contract

### Key Technical Decisions

- KTD1. Validate the verification flag, source name, and metadata inside the existing per-adapter exception boundary. `VerificationResult` requires string source names and string metadata keys. Preserve a usable source name in the failed result so callers can see which source was checked.

## Implementation Units

### U1. Isolate invalid responses before aggregation

- **Requirements** R1 and R2.
- **Files** `backend/tests/test_citation_verifier.py` and `backend/app/services/research/citation_verifier.py`.
- **Approach** Apply KTD1 in `_query_all_sources()` and feed its per-source results into the existing confidence calculation.
- **Execution note** Run the new direct `verify()` regression against base code before changing the verifier.
- **Test scenario** Pair a healthy adapter with responses that supply a truthy metadata string, a non-string metadata key, a non-string source name, or a non-boolean verification flag. For each response, verify that the result records both sources and satisfies R2.
- **Verification** The direct verifier and research-stage tests pass with the fix.

## Verification Contract

Run `tests/test_citation_verifier.py` and `tests/test_research_stage.py` with the installed backend interpreter and the offline scout helper. The orchestrator runs the broader documented gates in `CONTRIBUTING.md` on the host.

## Definition of Done

The plan, fix, and passing regression are committed locally. The untracked worker report records the baseline, test results, and host gates.
