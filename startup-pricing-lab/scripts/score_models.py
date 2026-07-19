#!/usr/bin/env python3
"""Validate and score Startup Pricing Lab analysis data."""

from __future__ import annotations

import argparse
import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


FACTORS = {
    "value_alignment": 5,
    "buyer_fit": 4,
    "cost_alignment": 4,
    "market_evidence": 3,
    "revenue_quality": 2,
    "simplicity": 2,
}

MODES = {"quick", "standard", "deep", "audit", "pre-launch", "lifetime-check"}
DELIVERY_TYPES = {
    "hosted-saas",
    "api",
    "local-software",
    "mobile-app",
    "digital-product",
    "service",
    "marketplace",
    "open-source-commercial",
    "other",
}
VALUE_FREQUENCIES = {"one-time", "occasional", "recurring", "continuous", "unknown"}
MODEL_TYPES = {
    "subscription",
    "per-seat",
    "one-time",
    "lifetime",
    "usage-based",
    "credits",
    "freemium",
    "hybrid",
    "outcome-based",
    "other",
}
LEVELS = {"low", "medium", "high", "unknown"}
YES_NO_UNKNOWN = {"yes", "no", "unknown"}
CONFIDENCE_LEVELS = {"low", "medium", "high", "unknown"}
SOURCE_KINDS = {"product", "market", "cost", "demand", "other"}


class AnalysisError(ValueError):
    """Raised when the input does not match the expected schema."""


def require_object(value: Any, location: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise AnalysisError(f"{location} must be an object")
    return value


def require_list(value: Any, location: str) -> list[Any]:
    if not isinstance(value, list):
        raise AnalysisError(f"{location} must be a list")
    return value


def require_text(value: Any, location: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AnalysisError(f"{location} must be non-empty text")
    return value.strip()


def optional_text(value: Any, location: str) -> str:
    if value in (None, ""):
        return ""
    return require_text(value, location)


def require_number_or_null(value: Any, location: str, *, minimum: float = 0) -> float | int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise AnalysisError(f"{location} must be a number or null")
    if value < minimum:
        raise AnalysisError(f"{location} must be at least {minimum}")
    return value


def require_date(value: Any, location: str) -> str:
    text = require_text(value, location)
    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError as error:
        raise AnalysisError(f"{location} must use YYYY-MM-DD") from error
    return text


def require_url(value: Any, location: str) -> str:
    text = require_text(value, location)
    parsed = urlparse(text)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise AnalysisError(f"{location} must be an absolute http(s) URL")
    return text


def validate_text_list(value: Any, location: str, *, allow_empty: bool = True) -> list[str]:
    items = require_list(value, location)
    if not allow_empty and not items:
        raise AnalysisError(f"{location} must not be empty")
    return [require_text(item, f"{location}[{index}]") for index, item in enumerate(items)]


def validate_product(raw: Any) -> dict[str, Any]:
    product = require_object(raw, "product")
    for field in (
        "name",
        "summary",
        "stage",
        "primary_user",
        "economic_buyer",
        "core_outcome",
        "geography",
        "currency",
        "current_pricing",
    ):
        require_text(product.get(field), f"product.{field}")
    if product.get("url") not in (None, ""):
        require_url(product.get("url"), "product.url")
    delivery_type = require_text(product.get("delivery_type"), "product.delivery_type")
    if delivery_type not in DELIVERY_TYPES:
        raise AnalysisError(f"product.delivery_type must be one of: {', '.join(sorted(DELIVERY_TYPES))}")
    frequency = require_text(product.get("value_frequency"), "product.value_frequency")
    if frequency not in VALUE_FREQUENCIES:
        raise AnalysisError(
            f"product.value_frequency must be one of: {', '.join(sorted(VALUE_FREQUENCIES))}"
        )
    return product


def validate_cost_profile(raw: Any) -> dict[str, Any]:
    profile = require_object(raw, "cost_profile")
    require_number_or_null(profile.get("upfront_cost_per_customer"), "cost_profile.upfront_cost_per_customer")
    require_number_or_null(
        profile.get("recurring_cost_per_customer_month"),
        "cost_profile.recurring_cost_per_customer_month",
    )
    require_text(profile.get("variable_cost_driver"), "cost_profile.variable_cost_driver")
    confidence = require_text(profile.get("cost_confidence"), "cost_profile.cost_confidence")
    if confidence not in CONFIDENCE_LEVELS:
        raise AnalysisError(
            f"cost_profile.cost_confidence must be one of: {', '.join(sorted(CONFIDENCE_LEVELS))}"
        )
    validate_text_list(profile.get("notes", []), "cost_profile.notes")
    return profile


def validate_sources(raw: Any) -> list[dict[str, Any]]:
    sources = require_list(raw, "evidence_sources")
    seen_urls: set[str] = set()
    normalized: list[dict[str, Any]] = []
    for index, raw_source in enumerate(sources):
        location = f"evidence_sources[{index}]"
        source = require_object(raw_source, location)
        require_text(source.get("title"), f"{location}.title")
        url = require_url(source.get("url"), f"{location}.url")
        if url in seen_urls:
            raise AnalysisError(f"Duplicate evidence source URL: {url}")
        seen_urls.add(url)
        kind = require_text(source.get("kind"), f"{location}.kind")
        if kind not in SOURCE_KINDS:
            raise AnalysisError(f"{location}.kind must be one of: {', '.join(sorted(SOURCE_KINDS))}")
        require_date(source.get("checked_at"), f"{location}.checked_at")
        require_text(source.get("note"), f"{location}.note")
        normalized.append(source)
    return normalized


def validate_competitors(raw: Any) -> list[dict[str, Any]]:
    competitors = require_list(raw, "competitors")
    seen_names: set[str] = set()
    seen_pricing_urls: set[str] = set()
    normalized: list[dict[str, Any]] = []
    for index, raw_competitor in enumerate(competitors):
        location = f"competitors[{index}]"
        competitor = require_object(raw_competitor, location)
        name = require_text(competitor.get("name"), f"{location}.name")
        if name.casefold() in seen_names:
            raise AnalysisError(f"Duplicate competitor name: {name}")
        seen_names.add(name.casefold())
        require_url(competitor.get("url"), f"{location}.url")
        pricing_url = require_url(competitor.get("pricing_url"), f"{location}.pricing_url")
        if pricing_url in seen_pricing_urls:
            raise AnalysisError(f"Duplicate competitor pricing URL: {pricing_url}")
        seen_pricing_urls.add(pricing_url)
        require_date(competitor.get("checked_at"), f"{location}.checked_at")
        for field in (
            "target_segment",
            "monetization_model",
            "value_metric",
            "currency",
            "free_option",
            "trial",
            "notes",
        ):
            require_text(competitor.get(field), f"{location}.{field}")
        plans = require_list(competitor.get("plans"), f"{location}.plans")
        if not plans:
            raise AnalysisError(f"{location}.plans must include at least one visible or contact-sales plan")
        for plan_index, raw_plan in enumerate(plans):
            plan_location = f"{location}.plans[{plan_index}]"
            plan = require_object(raw_plan, plan_location)
            require_text(plan.get("name"), f"{plan_location}.name")
            require_text(plan.get("display_price"), f"{plan_location}.display_price")
            require_number_or_null(plan.get("numeric_price"), f"{plan_location}.numeric_price")
            for field in ("interval", "unit", "notes"):
                require_text(plan.get(field), f"{plan_location}.{field}")
        normalized.append(competitor)
    return normalized


def validate_value_metric(raw: Any) -> dict[str, Any]:
    metric = require_object(raw, "value_metric")
    require_text(metric.get("recommended"), "value_metric.recommended")
    validate_text_list(metric.get("alternatives", []), "value_metric.alternatives")
    require_text(metric.get("rationale"), "value_metric.rationale")
    confidence = require_text(metric.get("confidence"), "value_metric.confidence")
    if confidence not in CONFIDENCE_LEVELS:
        raise AnalysisError(f"value_metric.confidence must be one of: {', '.join(sorted(CONFIDENCE_LEVELS))}")
    return metric


def validate_tier(raw: Any, location: str) -> dict[str, Any]:
    tier = require_object(raw, location)
    for field in (
        "name",
        "target_segment",
        "display_price",
        "billing_interval",
        "price_unit",
        "limits",
        "upgrade_trigger",
    ):
        require_text(tier.get(field), f"{location}.{field}")
    require_number_or_null(tier.get("numeric_price"), f"{location}.numeric_price")
    validate_text_list(tier.get("included"), f"{location}.included", allow_empty=False)
    return tier


def validate_pricing(raw: Any, location: str) -> dict[str, Any]:
    pricing = require_object(raw, location)
    for field in ("currency", "value_metric", "billing_unit", "trial", "free_plan"):
        require_text(pricing.get(field), f"{location}.{field}")

    low = require_number_or_null(pricing.get("low_hypothesis"), f"{location}.low_hypothesis")
    base = require_number_or_null(pricing.get("base_hypothesis"), f"{location}.base_hypothesis")
    high = require_number_or_null(pricing.get("high_hypothesis"), f"{location}.high_hypothesis")
    numeric = [value for value in (low, base, high) if value is not None]
    if len(numeric) == 3 and not low <= base <= high:
        raise AnalysisError(f"{location} hypotheses must satisfy low <= base <= high")

    discount = pricing.get("annual_discount_percent")
    if discount is not None:
        require_number_or_null(discount, f"{location}.annual_discount_percent")
        if discount > 50:
            raise AnalysisError(f"{location}.annual_discount_percent must not exceed 50")

    tiers = require_list(pricing.get("tiers"), f"{location}.tiers")
    if not tiers:
        raise AnalysisError(f"{location}.tiers must include at least one proposed paid or free tier")
    seen_names: set[str] = set()
    for index, raw_tier in enumerate(tiers):
        tier = validate_tier(raw_tier, f"{location}.tiers[{index}]")
        name = str(tier["name"]).casefold()
        if name in seen_names:
            raise AnalysisError(f"Duplicate tier name in {location}: {tier['name']}")
        seen_names.add(name)
    return pricing


def score_candidate(raw: Any, index: int) -> dict[str, Any]:
    location = f"candidates[{index}]"
    candidate = require_object(raw, location)
    for field in ("name", "billing_structure", "rationale"):
        require_text(candidate.get(field), f"{location}.{field}")
    model_type = require_text(candidate.get("model_type"), f"{location}.model_type")
    if model_type not in MODEL_TYPES:
        raise AnalysisError(f"{location}.model_type must be one of: {', '.join(sorted(MODEL_TYPES))}")

    evidence_urls = require_list(candidate.get("evidence_urls"), f"{location}.evidence_urls")
    if not evidence_urls:
        raise AnalysisError(f"{location}.evidence_urls must include at least one source")
    normalized_urls = [require_url(url, f"{location}.evidence_urls[{i}]") for i, url in enumerate(evidence_urls)]
    if len(set(normalized_urls)) != len(normalized_urls):
        raise AnalysisError(f"{location}.evidence_urls contains duplicates")

    score_inputs = require_object(candidate.get("scores"), f"{location}.scores")
    score_breakdown: dict[str, int] = {}
    raw_score = 0
    for factor, weight in FACTORS.items():
        value = score_inputs.get(factor)
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 5:
            raise AnalysisError(f"{location}.scores.{factor} must be an integer from 0 to 5")
        points = value * weight
        score_breakdown[factor] = points
        raw_score += points

    guardrails = require_object(candidate.get("guardrails"), f"{location}.guardrails")
    exposure = require_text(
        guardrails.get("recurring_cost_exposure"), f"{location}.guardrails.recurring_cost_exposure"
    )
    support = require_text(
        guardrails.get("lifetime_support_burden"), f"{location}.guardrails.lifetime_support_burden"
    )
    if exposure not in LEVELS:
        raise AnalysisError(f"{location}.guardrails.recurring_cost_exposure must be a risk level")
    if support not in LEVELS:
        raise AnalysisError(f"{location}.guardrails.lifetime_support_burden must be a risk level")
    cost_coverage = require_text(
        guardrails.get("cost_coverage"), f"{location}.guardrails.cost_coverage"
    )
    metering = require_text(
        guardrails.get("metering_feasible"), f"{location}.guardrails.metering_feasible"
    )
    if cost_coverage not in YES_NO_UNKNOWN:
        raise AnalysisError(f"{location}.guardrails.cost_coverage must be yes, no, or unknown")
    if metering not in YES_NO_UNKNOWN:
        raise AnalysisError(f"{location}.guardrails.metering_feasible must be yes, no, or unknown")
    require_text(guardrails.get("usage_cap"), f"{location}.guardrails.usage_cap")
    explicit_disqualifiers = validate_text_list(
        guardrails.get("disqualifiers", []), f"{location}.guardrails.disqualifiers"
    )

    pricing = validate_pricing(candidate.get("pricing"), f"{location}.pricing")
    validate_text_list(candidate.get("risks", []), f"{location}.risks")

    penalties: list[dict[str, Any]] = []
    blocked_reasons = list(explicit_disqualifiers)

    def penalize(points: int, reason: str) -> None:
        penalties.append({"points": points, "reason": reason})

    if len(normalized_urls) < 2:
        penalize(5, "Fewer than two direct evidence sources support this model.")
    if cost_coverage == "unknown":
        penalize(5, "Cost coverage is unknown.")
    elif cost_coverage == "no":
        blocked_reasons.append("The proposed price does not cover known costs.")

    if model_type == "lifetime":
        base = pricing.get("base_hypothesis")
        if base is None or base <= 0:
            raise AnalysisError(f"{location}.pricing.base_hypothesis must be positive for lifetime pricing")
        if exposure == "high":
            blocked_reasons.append("High recurring-cost exposure makes lifetime pricing unsafe.")
        elif exposure == "medium":
            penalize(15, "Lifetime pricing carries medium recurring-cost exposure.")
        elif exposure == "unknown":
            penalize(10, "Recurring-cost exposure is unknown for the lifetime obligation.")
        if support == "high":
            blocked_reasons.append("High perpetual support burden makes lifetime pricing unsafe.")
        elif support == "medium":
            penalize(10, "Lifetime support burden is material.")
        elif support == "unknown":
            penalize(5, "Lifetime support burden is unknown.")

    if model_type in {"usage-based", "credits", "hybrid"}:
        if metering == "no":
            blocked_reasons.append("The usage or credit unit cannot be measured reliably.")
        elif metering == "unknown":
            penalize(10, "Metering feasibility is unknown.")

    adjusted_score = max(0, raw_score - sum(item["points"] for item in penalties))
    if blocked_reasons or adjusted_score < 45:
        status = "REJECT"
    else:
        status = "TEST"

    scored = deepcopy(candidate)
    scored["score_breakdown"] = score_breakdown
    scored["raw_score"] = raw_score
    scored["penalties"] = penalties
    scored["blocked_reasons"] = list(dict.fromkeys(blocked_reasons))
    scored["adjusted_score"] = adjusted_score
    scored["status"] = status
    return scored


def validate_roadmap(raw: Any, mode: str) -> list[dict[str, Any]]:
    roadmap = require_list(raw, "roadmap")
    minimum = 7 if mode == "quick" else 14
    maximum = 14
    if not minimum <= len(roadmap) <= maximum:
        expected = "7 to 14" if mode == "quick" else "exactly 14"
        raise AnalysisError(f"roadmap must contain {expected} days in {mode} mode")
    seen_days: set[int] = set()
    normalized: list[dict[str, Any]] = []
    for index, raw_day in enumerate(roadmap):
        location = f"roadmap[{index}]"
        day = require_object(raw_day, location)
        day_number = day.get("day")
        if isinstance(day_number, bool) or not isinstance(day_number, int) or not 1 <= day_number <= 14:
            raise AnalysisError(f"{location}.day must be an integer from 1 to 14")
        if day_number in seen_days:
            raise AnalysisError(f"Duplicate roadmap day: {day_number}")
        seen_days.add(day_number)
        for field in ("hypothesis", "segment", "action", "asset", "metric", "decision_rule"):
            require_text(day.get(field), f"{location}.{field}")
        normalized.append(day)
    if seen_days != set(range(1, len(roadmap) + 1)):
        raise AnalysisError("roadmap days must be sequential starting at 1")
    return normalized


def recommendation_confidence(
    competitors: list[dict[str, Any]],
    sources: list[dict[str, Any]],
    cost_profile: dict[str, Any],
    primary: dict[str, Any] | None,
) -> str:
    if primary is None:
        return "low"
    direct_evidence = len(primary.get("evidence_urls", []))
    demand_sources = sum(1 for source in sources if source.get("kind") == "demand")
    cost_confidence = cost_profile.get("cost_confidence")
    if (
        len(competitors) >= 5
        and direct_evidence >= 2
        and demand_sources >= 1
        and cost_confidence in {"medium", "high"}
    ):
        return "high"
    if len(competitors) >= 3 and direct_evidence >= 1:
        return "medium"
    return "low"


def lifetime_verdict(candidates: list[dict[str, Any]], cost_confidence: str) -> dict[str, Any]:
    lifetime = [candidate for candidate in candidates if candidate.get("model_type") == "lifetime"]
    if not lifetime:
        return {
            "verdict": "INSUFFICIENT_EVIDENCE",
            "candidate_name": "No lifetime candidate",
            "score": None,
            "reason": "Lifetime pricing was not evaluated.",
        }
    candidate = sorted(lifetime, key=lambda item: -int(item.get("adjusted_score", 0)))[0]
    blocked = candidate.get("blocked_reasons", [])
    score = int(candidate.get("adjusted_score", 0))
    guardrails = candidate.get("guardrails", {})
    if blocked or score < 55:
        verdict = "NOT_RECOMMENDED"
        reason = blocked[0] if blocked else "The lifetime candidate does not meet the minimum fit threshold."
    elif (
        score >= 75
        and guardrails.get("recurring_cost_exposure") == "low"
        and guardrails.get("lifetime_support_burden") == "low"
        and guardrails.get("cost_coverage") == "yes"
        and cost_confidence in {"medium", "high"}
    ):
        verdict = "VIABLE"
        reason = "The capped lifetime hypothesis aligns with known costs and support obligations."
    else:
        verdict = "LIMITED_TEST"
        reason = "Use only as a capped experiment while validating cost, support, and buyer quality."
    return {
        "verdict": verdict,
        "candidate_name": candidate.get("name"),
        "score": score,
        "reason": reason,
    }


def score_analysis(raw: dict[str, Any]) -> dict[str, Any]:
    if raw.get("schema_version") != 1:
        raise AnalysisError("schema_version must be 1")
    require_date(raw.get("generated_at"), "generated_at")
    mode = require_text(raw.get("mode"), "mode")
    if mode not in MODES:
        raise AnalysisError(f"mode must be one of: {', '.join(sorted(MODES))}")

    product = validate_product(raw.get("product"))
    validate_text_list(raw.get("assumptions", []), "assumptions")
    cost_profile = validate_cost_profile(raw.get("cost_profile"))
    sources = validate_sources(raw.get("evidence_sources"))
    competitors = validate_competitors(raw.get("competitors"))
    validate_text_list(raw.get("market_findings", []), "market_findings")
    validate_value_metric(raw.get("value_metric"))

    raw_candidates = require_list(raw.get("candidates"), "candidates")
    if len(raw_candidates) < 2:
        raise AnalysisError("candidates must include at least two monetization models")
    scored_candidates = [score_candidate(candidate, index) for index, candidate in enumerate(raw_candidates)]
    names = [str(candidate["name"]).casefold() for candidate in scored_candidates]
    if len(set(names)) != len(names):
        raise AnalysisError("candidate names must be unique")

    eligible = sorted(
        [candidate for candidate in scored_candidates if candidate["status"] != "REJECT"],
        key=lambda item: (-item["adjusted_score"], -item["raw_score"], str(item["name"]).casefold()),
    )
    primary = eligible[0] if eligible else None
    for candidate in scored_candidates:
        if primary is candidate:
            candidate["status"] = "PRIMARY"
        elif candidate["status"] != "REJECT" and candidate["adjusted_score"] >= 60:
            candidate["status"] = "ALTERNATIVE"

    scored_candidates.sort(
        key=lambda item: (
            item["status"] == "REJECT",
            -item["adjusted_score"],
            str(item["name"]).casefold(),
        )
    )
    for rank, candidate in enumerate(scored_candidates, start=1):
        candidate["rank"] = rank

    copy = require_object(raw.get("pricing_page_copy"), "pricing_page_copy")
    for field in ("headline", "subheadline", "recommended_badge"):
        require_text(copy.get(field), f"pricing_page_copy.{field}")
    validate_text_list(copy.get("faq_points"), "pricing_page_copy.faq_points", allow_empty=False)
    roadmap = validate_roadmap(raw.get("roadmap"), mode)
    validate_text_list(raw.get("limitations", []), "limitations")

    confidence = recommendation_confidence(competitors, sources, cost_profile, primary)
    if primary is None:
        recommendation = {
            "candidate_name": None,
            "model_type": None,
            "adjusted_score": None,
            "decision_strength": "insufficient",
            "confidence": "low",
            "reason": "No candidate survived the pricing guardrails.",
        }
    else:
        score = int(primary["adjusted_score"])
        strength = "strong" if score >= 80 else "moderate" if score >= 65 else "provisional"
        recommendation = {
            "candidate_name": primary.get("name"),
            "model_type": primary.get("model_type"),
            "adjusted_score": score,
            "decision_strength": strength,
            "confidence": confidence,
            "reason": primary.get("rationale"),
        }

    warnings: list[str] = []
    required_competitors = 0 if mode == "pre-launch" else 3
    if len(competitors) < required_competitors:
        warnings.append(
            f"Only {len(competitors)} competitor pricing sources were supplied; {required_competitors} are expected."
        )
    if mode in {"standard", "deep", "audit", "pre-launch", "lifetime-check"} and len(scored_candidates) < 4:
        warnings.append("Fewer than four monetization candidates were compared.")
    if not any(candidate.get("model_type") in {"subscription", "per-seat"} for candidate in scored_candidates):
        warnings.append("No recurring subscription candidate was evaluated.")
    if not any(candidate.get("model_type") in {"one-time", "lifetime"} for candidate in scored_candidates):
        warnings.append("No one-time or lifetime candidate was evaluated.")
    if not any(source.get("kind") == "demand" for source in sources):
        warnings.append("No transaction or direct demand evidence was supplied; prices remain hypotheses.")
    if cost_profile.get("cost_confidence") == "unknown":
        warnings.append("Cost confidence is unknown; validate unit economics before publishing prices.")
    if primary is None:
        warnings.append("No monetization model passed the minimum fit and safety thresholds.")

    output = deepcopy(raw)
    output["product"] = product
    output["evidence_sources"] = sources
    output["competitors"] = competitors
    output["candidates"] = scored_candidates
    output["roadmap"] = roadmap
    output["recommendation"] = recommendation
    output["lifetime_verdict"] = lifetime_verdict(scored_candidates, str(cost_profile.get("cost_confidence")))
    output["quality_warnings"] = warnings
    output["scored_at"] = datetime.now(timezone.utc).isoformat()
    output["scoring_method"] = {
        "scale": "0-5 per factor",
        "weights": FACTORS,
        "maximum_raw_score": 100,
        "penalties_and_disqualifiers": True,
    }
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Unscored pricing analysis JSON")
    parser.add_argument("output", type=Path, help="Scored pricing analysis JSON")
    args = parser.parse_args()

    raw = json.loads(args.input.expanduser().read_text(encoding="utf-8"))
    analysis = require_object(raw, "root")
    scored = score_analysis(analysis)

    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(scored, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    primary = scored["recommendation"].get("candidate_name") or "none"
    print(f"Scored {len(scored['candidates'])} pricing models; primary: {primary}. Output: {output}")


if __name__ == "__main__":
    try:
        main()
    except (AnalysisError, json.JSONDecodeError, OSError) as error:
        raise SystemExit(f"Error: {error}") from error
