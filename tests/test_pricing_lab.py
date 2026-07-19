#!/usr/bin/env python3

from __future__ import annotations

import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


score_models = load_module(
    "score_models", ROOT / "startup-pricing-lab" / "scripts" / "score_models.py"
)
generate_report = load_module(
    "generate_report", ROOT / "startup-pricing-lab" / "scripts" / "generate_report.py"
)


def pricing(base: int, *, interval: str = "month") -> dict:
    return {
        "currency": "USD",
        "value_metric": "workspace with included usage",
        "low_hypothesis": max(1, base - 10),
        "base_hypothesis": base,
        "high_hypothesis": base + 20,
        "billing_unit": "workspace/month" if interval == "month" else "account",
        "annual_discount_percent": 20 if interval == "month" else None,
        "trial": "14-day trial" if interval == "month" else "Not applicable",
        "free_plan": "No free plan",
        "tiers": [
            {
                "name": "Pro",
                "target_segment": "Small product teams",
                "display_price": f"${base}/{interval}" if interval != "one-time" else f"${base} one-time",
                "numeric_price": base,
                "billing_interval": interval,
                "price_unit": "workspace",
                "included": ["Core workflow", "Included usage"],
                "limits": "Capped monthly usage",
                "upgrade_trigger": "Higher usage or more workspaces",
            }
        ],
    }


def candidate(
    name: str,
    model_type: str,
    values: tuple[int, int, int, int, int, int],
    *,
    exposure: str = "low",
    support: str = "low",
    coverage: str = "yes",
    metering: str = "yes",
    disqualifiers: list[str] | None = None,
    base: int = 29,
) -> dict:
    keys = (
        "value_alignment",
        "buyer_fit",
        "cost_alignment",
        "market_evidence",
        "revenue_quality",
        "simplicity",
    )
    interval = "one-time" if model_type in {"one-time", "lifetime"} else "month"
    return {
        "name": name,
        "model_type": model_type,
        "billing_structure": "A concrete and understandable billing structure",
        "rationale": "This candidate is evaluated against value, buyer, cost, and market evidence.",
        "evidence_urls": ["https://example.com", "https://competitor.example/pricing"],
        "scores": dict(zip(keys, values)),
        "guardrails": {
            "recurring_cost_exposure": exposure,
            "lifetime_support_burden": support,
            "cost_coverage": coverage,
            "metering_feasible": metering,
            "usage_cap": "A defined monthly or lifetime cap",
            "disqualifiers": disqualifiers or [],
        },
        "pricing": pricing(base, interval=interval),
        "risks": ["The price still requires transaction evidence."],
    }


def competitor(index: int) -> dict:
    return {
        "name": f"Competitor {index}",
        "url": f"https://competitor{index}.example",
        "pricing_url": f"https://competitor{index}.example/pricing",
        "checked_at": "2026-07-19",
        "target_segment": "Small product teams",
        "monetization_model": "tiered subscription",
        "value_metric": "workspace",
        "currency": "USD",
        "free_option": "Limited free plan",
        "trial": "14 days",
        "plans": [
            {
                "name": "Pro",
                "display_price": f"${20 + index}/month",
                "numeric_price": 20 + index,
                "interval": "month",
                "unit": "workspace",
                "notes": "Displayed on the official pricing page.",
            }
        ],
        "notes": "Comparable recurring product.",
    }


def base_analysis() -> dict:
    return {
        "schema_version": 1,
        "generated_at": "2026-07-19",
        "mode": "standard",
        "product": {
            "name": "Example",
            "url": "https://example.com",
            "summary": "A hosted AI workflow for product teams.",
            "stage": "public beta",
            "primary_user": "Product founders",
            "economic_buyer": "The founder",
            "core_outcome": "Prioritize customer evidence faster.",
            "delivery_type": "hosted-saas",
            "value_frequency": "recurring",
            "geography": "English-speaking markets",
            "currency": "USD",
            "current_pricing": "No paid plan",
        },
        "assumptions": ["No transaction data was supplied."],
        "cost_profile": {
            "upfront_cost_per_customer": None,
            "recurring_cost_per_customer_month": None,
            "variable_cost_driver": "AI inference and support",
            "cost_confidence": "unknown",
            "notes": ["Measure variable cost before launch."],
        },
        "evidence_sources": [
            {
                "title": "Product page",
                "url": "https://example.com",
                "kind": "product",
                "checked_at": "2026-07-19",
                "note": "Shows a recurring hosted workflow.",
            },
            {
                "title": "Comparable pricing",
                "url": "https://competitor.example/pricing",
                "kind": "market",
                "checked_at": "2026-07-19",
                "note": "Shows a recurring comparable offer.",
            },
        ],
        "competitors": [competitor(index) for index in range(1, 4)],
        "market_findings": ["Comparable hosted tools use recurring pricing."],
        "value_metric": {
            "recommended": "workspace with included usage",
            "alternatives": ["credits", "per seat"],
            "rationale": "It connects baseline access with cost protection.",
            "confidence": "medium",
        },
        "candidates": [
            candidate("Monthly with annual option", "subscription", (5, 5, 5, 4, 5, 4)),
            candidate(
                "Lifetime access",
                "lifetime",
                (3, 4, 1, 2, 1, 5),
                exposure="high",
                support="high",
                coverage="unknown",
                base=249,
            ),
            candidate(
                "Pure usage pricing",
                "usage-based",
                (4, 2, 4, 2, 3, 2),
                metering="no",
            ),
            candidate("One-time purchase", "one-time", (2, 3, 2, 2, 2, 5), base=79),
        ],
        "pricing_page_copy": {
            "headline": "Pricing that grows with your validated work",
            "subheadline": "Start with one workspace and upgrade with usage.",
            "recommended_badge": "Best for active teams",
            "faq_points": ["Define usage clearly.", "Explain annual billing."],
        },
        "roadmap": [
            {
                "day": day,
                "hypothesis": f"Pricing hypothesis {day}",
                "segment": "Primary buyer",
                "action": f"Run validation action {day}",
                "asset": f"Validation asset {day}",
                "metric": f"Observed pricing signal {day}",
                "decision_rule": "Keep the hypothesis only if it improves qualified purchase intent without worsening cost risk.",
            }
            for day in range(1, 15)
        ],
        "limitations": ["Competitor prices do not establish willingness to pay."],
    }


class PricingLabTests(unittest.TestCase):
    def test_subscription_wins_and_unsafe_lifetime_is_rejected(self):
        result = score_models.score_analysis(base_analysis())
        self.assertEqual(result["recommendation"]["model_type"], "subscription")
        self.assertEqual(result["lifetime_verdict"]["verdict"], "NOT_RECOMMENDED")
        lifetime = next(item for item in result["candidates"] if item["model_type"] == "lifetime")
        self.assertEqual(lifetime["status"], "REJECT")
        self.assertTrue(lifetime["blocked_reasons"])

    def test_usage_model_without_metering_is_rejected(self):
        result = score_models.score_analysis(base_analysis())
        usage = next(item for item in result["candidates"] if item["model_type"] == "usage-based")
        self.assertEqual(usage["status"], "REJECT")
        self.assertIn("cannot be measured", usage["blocked_reasons"][0])

    def test_invalid_score_is_rejected(self):
        analysis = base_analysis()
        analysis["candidates"][0]["scores"]["value_alignment"] = 6
        with self.assertRaises(score_models.AnalysisError):
            score_models.score_analysis(analysis)

    def test_incomplete_standard_roadmap_is_rejected(self):
        analysis = base_analysis()
        analysis["roadmap"] = analysis["roadmap"][:13]
        with self.assertRaises(score_models.AnalysisError):
            score_models.score_analysis(analysis)

    def test_capped_costed_lifetime_can_be_viable(self):
        analysis = base_analysis()
        analysis["cost_profile"]["cost_confidence"] = "high"
        analysis["evidence_sources"].append(
            {
                "title": "Paid pilot evidence",
                "url": "https://example.com/pilot-evidence",
                "kind": "demand",
                "checked_at": "2026-07-19",
                "note": "A user-supplied record of paid pilot acceptance.",
            }
        )
        lifetime = analysis["candidates"][1]
        lifetime["scores"] = {
            "value_alignment": 5,
            "buyer_fit": 5,
            "cost_alignment": 5,
            "market_evidence": 4,
            "revenue_quality": 4,
            "simplicity": 5,
        }
        lifetime["guardrails"].update(
            {
                "recurring_cost_exposure": "low",
                "lifetime_support_burden": "low",
                "cost_coverage": "yes",
                "usage_cap": "100 founding customers and a fixed lifetime credit allowance",
            }
        )
        analysis["candidates"][0]["scores"] = {
            "value_alignment": 3,
            "buyer_fit": 3,
            "cost_alignment": 3,
            "market_evidence": 3,
            "revenue_quality": 3,
            "simplicity": 3,
        }
        result = score_models.score_analysis(analysis)
        self.assertEqual(result["recommendation"]["model_type"], "lifetime")
        self.assertEqual(result["lifetime_verdict"]["verdict"], "VIABLE")

    def test_report_and_csv_are_generated(self):
        result = score_models.score_analysis(base_analysis())
        report = generate_report.build_report(result)
        self.assertIn("# Startup Pricing Lab", report)
        self.assertIn("Monthly with annual option", report)
        self.assertIn("NOT_RECOMMENDED", report)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "roadmap.csv"
            generate_report.write_roadmap(output, result)
            with output.open(encoding="utf-8", newline="") as handle:
                rows = list(csv.reader(handle))
            self.assertEqual(len(rows), 15)


if __name__ == "__main__":
    unittest.main()
