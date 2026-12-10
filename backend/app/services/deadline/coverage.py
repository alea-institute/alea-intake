"""Print the deadline registry as JSON with `python -m app.services.deadline.coverage`."""

from __future__ import annotations

import argparse
import json
from collections.abc import Iterable
from operator import attrgetter
from typing import TypedDict

from app.services.deadline.rules import RULES, DeadlineRule


class RuleCoverage(TypedDict):
    id: str
    jurisdiction: str | None
    domains: list[str] | None
    has_citation: bool


class CoverageReport(TypedDict):
    jurisdictions: dict[str, list[RuleCoverage]]
    jurisdiction_agnostic: list[RuleCoverage]


def build_coverage_report(
    rules: Iterable[DeadlineRule], *, jurisdiction: str | None = None
) -> CoverageReport:
    """Read configured scope and citation presence without evaluating rules."""
    scoped: dict[str, list[RuleCoverage]] = {} if jurisdiction is None else {jurisdiction: []}
    agnostic: list[RuleCoverage] = []

    for rule in sorted(rules, key=attrgetter("id")):
        if jurisdiction is not None and rule.jurisdiction not in (None, jurisdiction):
            continue

        row: RuleCoverage = {
            "id": rule.id,
            "jurisdiction": rule.jurisdiction,
            "domains": sorted(rule.domains) if rule.domains is not None else None,
            "has_citation": bool(rule.citation.strip()),
        }
        if rule.jurisdiction is None:
            agnostic.append(row)
        else:
            scoped.setdefault(rule.jurisdiction, []).append(row)

    return {"jurisdictions": dict(sorted(scoped.items())), "jurisdiction_agnostic": agnostic}


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the configured deadline rule inventory as JSON.")
    parser.add_argument(
        "--jurisdiction",
        help="Show scoped rules for this exact registry code (such as MN or US) plus jurisdiction-agnostic rules.",
    )
    args = parser.parse_args()
    print(json.dumps(build_coverage_report(RULES, jurisdiction=args.jurisdiction), indent=2))


if __name__ == "__main__":
    main()
