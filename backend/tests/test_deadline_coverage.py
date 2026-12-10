"""Tests for the deadline registry inventory and its local JSON entry point."""

import json
import subprocess
import sys

import pytest

from app.services.deadline.coverage import build_coverage_report
from app.services.deadline.rules import RULES, DeadlineRule


def _rule(rule_id, jurisdiction, domains=None, citation="Synthetic citation"):
    def unexpected_call(*_args):
        pytest.fail("Inventory must only read rule metadata")

    return DeadlineRule(
        id=rule_id,
        jurisdiction=jurisdiction,
        citation=citation,
        urgency="low",
        hedge_text="Synthetic hedge",
        applies=unexpected_call,
        compute=unexpected_call,
        domains=domains,
    )


def test_mixed_registry_reports_configured_scope_and_citation_presence():
    rules = [
        _rule("federal", "US"),
        _rule("mn_z", "MN", frozenset({"family", "consumer_debt"}), citation=" \t"),
        _rule("generic", None, frozenset({"family"})),
        _rule("mn_a", "MN", frozenset(), citation=""),
    ]

    assert build_coverage_report(iter(rules)) == {
        "jurisdictions": {
            "MN": [
                {"id": "mn_a", "jurisdiction": "MN", "domains": [], "has_citation": False},
                {
                    "id": "mn_z",
                    "jurisdiction": "MN",
                    "domains": ["consumer_debt", "family"],
                    "has_citation": False,
                },
            ],
            "US": [{"id": "federal", "jurisdiction": "US", "domains": None, "has_citation": True}],
        },
        "jurisdiction_agnostic": [
            {"id": "generic", "jurisdiction": None, "domains": ["family"], "has_citation": True},
        ],
    }


def test_requested_jurisdiction_without_scoped_rules_is_explicit():
    rules = [_rule("federal", "US"), _rule("generic", None)]

    assert build_coverage_report(rules, jurisdiction="ZZ") == {
        "jurisdictions": {"ZZ": []},
        "jurisdiction_agnostic": [
            {"id": "generic", "jurisdiction": None, "domains": None, "has_citation": True},
        ],
    }


def test_real_registry_is_exhaustive_and_sorted_independently_of_input_order():
    report = build_coverage_report(RULES)

    assert json.dumps(report) == json.dumps(build_coverage_report(reversed(RULES)))
    assert list(report["jurisdictions"]) == sorted({rule.jurisdiction for rule in RULES if rule.jurisdiction is not None})

    for jurisdiction, rows in [*report["jurisdictions"].items(), (None, report["jurisdiction_agnostic"])]:
        configured = sorted((rule for rule in RULES if rule.jurisdiction == jurisdiction), key=lambda rule: rule.id)
        assert [row["id"] for row in rows] == [rule.id for rule in configured]


@pytest.mark.parametrize("jurisdiction", [None, "MN", "ZZ"])
def test_module_prints_json_for_requested_scope(jurisdiction):
    args = [sys.executable, "-m", "app.services.deadline.coverage"]
    if jurisdiction is not None:
        args.extend(["--jurisdiction", jurisdiction])

    result = subprocess.run(args, capture_output=True, text=True, check=True, timeout=10)

    assert result.stderr == ""
    assert json.loads(result.stdout) == build_coverage_report(RULES, jurisdiction=jurisdiction)
    if jurisdiction == "MN":
        jurisdictions = json.loads(result.stdout)["jurisdictions"]
        assert list(jurisdictions) == ["MN"]
        assert jurisdictions["MN"]
