#!/usr/bin/env python3
"""Generate a native Markdown pricing report and CSV validation roadmap."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


STATUS_LABELS = {
    "PRIMARY": "🟢 PRIMARY",
    "ALTERNATIVE": "🔵 ALTERNATIVE",
    "TEST": "🟡 TEST",
    "REJECT": "⚪ REJECT",
}


def load_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.expanduser().read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Scored analysis must be a JSON object")
    return value


def inline(value: Any, fallback: str = "Not supplied") -> str:
    text = str(value if value not in (None, "") else fallback)
    return " ".join(text.replace("\r", " ").replace("\n", " ").split())


def cell(value: Any, fallback: str = "—") -> str:
    return inline(value, fallback).replace("|", "\\|")


def safe_url(value: Any) -> str:
    rendered = inline(value, "")
    if rendered.startswith("https://") or rendered.startswith("http://"):
        return rendered.replace(" ", "%20").replace(")", "%29")
    return ""


def link(label: Any, url: Any) -> str:
    rendered_label = inline(label).replace("[", "\\[").replace("]", "\\]")
    rendered_url = safe_url(url)
    return f"[{rendered_label}]({rendered_url})" if rendered_url else rendered_label


def bullets(values: Any, fallback: str) -> list[str]:
    if not isinstance(values, list) or not values:
        return [f"- {fallback}"]
    return [f"- {inline(value)}" for value in values]


def money(value: Any, currency: Any, fallback: str = "Unknown") -> str:
    if value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
        return fallback
    amount = f"{value:,.2f}".rstrip("0").rstrip(".")
    code = inline(currency, "")
    symbols = {"USD": "$", "EUR": "€", "GBP": "£"}
    return f"{symbols.get(code.upper(), code + ' ')}{amount}"


def find_primary(candidates: list[dict[str, Any]]) -> dict[str, Any] | None:
    return next((candidate for candidate in candidates if candidate.get("status") == "PRIMARY"), None)


def joined(values: Any, fallback: str = "—") -> str:
    if not isinstance(values, list) or not values:
        return fallback
    return ", ".join(inline(value) for value in values)


def build_report(analysis: dict[str, Any]) -> str:
    product = analysis.get("product") if isinstance(analysis.get("product"), dict) else {}
    cost = analysis.get("cost_profile") if isinstance(analysis.get("cost_profile"), dict) else {}
    value_metric = analysis.get("value_metric") if isinstance(analysis.get("value_metric"), dict) else {}
    recommendation = (
        analysis.get("recommendation") if isinstance(analysis.get("recommendation"), dict) else {}
    )
    lifetime = (
        analysis.get("lifetime_verdict")
        if isinstance(analysis.get("lifetime_verdict"), dict)
        else {}
    )
    candidates = [item for item in analysis.get("candidates", []) if isinstance(item, dict)]
    competitors = [item for item in analysis.get("competitors", []) if isinstance(item, dict)]
    sources = [item for item in analysis.get("evidence_sources", []) if isinstance(item, dict)]
    primary = find_primary(candidates)
    primary_pricing = primary.get("pricing", {}) if isinstance(primary, dict) else {}
    currency = primary_pricing.get("currency") or product.get("currency")
    base = money(primary_pricing.get("base_hypothesis"), currency)
    billing_unit = inline(primary_pricing.get("billing_unit"), "billing unit unknown")

    if primary:
        verdict = (
            f"Recommend **{inline(primary.get('name'))}** as the best current hypothesis "
            f"(**{base} per {billing_unit}**, {primary.get('adjusted_score', 0)}/100). "
            f"Lifetime decision: **{inline(lifetime.get('verdict'))}**."
        )
    else:
        verdict = "No pricing model passed the current evidence and safety thresholds. Gather cost and demand evidence before publishing prices."

    lines = [
        "# Startup Pricing Lab",
        "",
        "## Pricing verdict",
        "",
        f"> {verdict}",
        "",
        "| Decision brief | Result |",
        "|---|---|",
        f"| Startup | {link(product.get('name'), product.get('url'))} |",
        f"| Primary model | {cell(recommendation.get('candidate_name'))} |",
        f"| Base price hypothesis | {cell(base)} per {cell(billing_unit)} |",
        f"| Decision strength | {cell(recommendation.get('decision_strength'))} |",
        f"| Evidence confidence | {cell(recommendation.get('confidence'))} |",
        f"| Lifetime | **{cell(lifetime.get('verdict'))}** |",
        f"| Generated | {cell(analysis.get('generated_at'))} |",
        "",
        "## Product and economic context",
        "",
        f"**Product:** {link(product.get('name'), product.get('url'))}  ",
        f"**What it does:** {inline(product.get('summary'))}  ",
        f"**Stage:** {inline(product.get('stage'))}  ",
        f"**Primary user:** {inline(product.get('primary_user'))}  ",
        f"**Economic buyer:** {inline(product.get('economic_buyer'))}  ",
        f"**Core outcome:** {inline(product.get('core_outcome'))}  ",
        f"**Delivery:** {inline(product.get('delivery_type'))}  ",
        f"**Value frequency:** {inline(product.get('value_frequency'))}  ",
        f"**Current pricing:** {inline(product.get('current_pricing'))}  ",
        f"**Market and currency:** {inline(product.get('geography'))} · {inline(product.get('currency'))}",
        "",
        "### Cost profile",
        "",
        "| Cost input | Current evidence |",
        "|---|---|",
        f"| Upfront cost per customer | {money(cost.get('upfront_cost_per_customer'), product.get('currency'))} |",
        f"| Recurring cost per customer/month | {money(cost.get('recurring_cost_per_customer_month'), product.get('currency'))} |",
        f"| Variable cost driver | {cell(cost.get('variable_cost_driver'))} |",
        f"| Cost confidence | {cell(cost.get('cost_confidence'))} |",
        "",
        *bullets(cost.get("notes"), "No cost notes supplied."),
        "",
        "### Assumptions",
        "",
        *bullets(analysis.get("assumptions"), "No assumptions were recorded."),
        "",
        "## Recommended monetization model",
        "",
    ]

    if primary:
        guardrails = primary.get("guardrails") if isinstance(primary.get("guardrails"), dict) else {}
        penalties = primary.get("penalties") if isinstance(primary.get("penalties"), list) else []
        lines.extend(
            [
                f"### {inline(primary.get('name'))}",
                "",
                f"**{STATUS_LABELS.get(primary.get('status'), inline(primary.get('status')))} · "
                f"{primary.get('adjusted_score', 0)}/100 · {inline(recommendation.get('confidence'))} confidence**",
                "",
                inline(primary.get("rationale")),
                "",
                f"- **Structure:** {inline(primary.get('billing_structure'))}",
                f"- **Value metric:** {inline(primary_pricing.get('value_metric'))}",
                f"- **Price range:** {money(primary_pricing.get('low_hypothesis'), currency)} → "
                f"**{money(primary_pricing.get('base_hypothesis'), currency)}** → "
                f"{money(primary_pricing.get('high_hypothesis'), currency)} per {billing_unit}",
                f"- **Annual discount:** {inline(primary_pricing.get('annual_discount_percent'), 'Not recommended')}%"
                if primary_pricing.get("annual_discount_percent") is not None
                else "- **Annual discount:** Not recommended or not applicable",
                f"- **Trial:** {inline(primary_pricing.get('trial'))}",
                f"- **Free plan:** {inline(primary_pricing.get('free_plan'))}",
                f"- **Cost coverage:** {inline(guardrails.get('cost_coverage'))}",
                f"- **Usage protection:** {inline(guardrails.get('usage_cap'))}",
                "",
            ]
        )
        if penalties:
            lines.extend(["### Penalties and uncertainty", ""])
            for penalty in penalties:
                if isinstance(penalty, dict):
                    lines.append(f"- **−{inline(penalty.get('points'))} points:** {inline(penalty.get('reason'))}")
            lines.append("")
    else:
        lines.extend(["No model is currently safe enough to recommend.", ""])

    lines.extend(
        [
            "## Proposed plans",
            "",
            "| Plan | For whom | Price | Included | Limits | Upgrade trigger |",
            "|---|---|---:|---|---|---|",
        ]
    )
    tiers = primary_pricing.get("tiers", []) if isinstance(primary_pricing, dict) else []
    if isinstance(tiers, list) and tiers:
        for tier in tiers:
            if not isinstance(tier, dict):
                continue
            lines.append(
                f"| **{cell(tier.get('name'))}** | {cell(tier.get('target_segment'))} | "
                f"{cell(tier.get('display_price'))} | {cell(joined(tier.get('included')))} | "
                f"{cell(tier.get('limits'))} | {cell(tier.get('upgrade_trigger'))} |"
            )
    else:
        lines.append("| — | No safe tier proposal | — | — | — | — |")

    lines.extend(
        [
            "",
            "## Monetization model comparison",
            "",
            "| Rank | Model | Type | Raw | Adjusted | Status | Main risk or penalty |",
            "|---:|---|---|---:|---:|---|---|",
        ]
    )
    for candidate in candidates:
        blocked = candidate.get("blocked_reasons", [])
        penalties = candidate.get("penalties", [])
        if isinstance(blocked, list) and blocked:
            reason = inline(blocked[0])
        elif isinstance(penalties, list) and penalties and isinstance(penalties[0], dict):
            reason = inline(penalties[0].get("reason"))
        else:
            risks = candidate.get("risks", [])
            reason = inline(risks[0]) if isinstance(risks, list) and risks else "No critical risk recorded"
        lines.append(
            f"| {cell(candidate.get('rank'))} | **{cell(candidate.get('name'))}** | "
            f"{cell(candidate.get('model_type'))} | {cell(candidate.get('raw_score'))} | "
            f"**{cell(candidate.get('adjusted_score'))}** | "
            f"{cell(STATUS_LABELS.get(candidate.get('status'), candidate.get('status')))} | {cell(reason)} |"
        )

    lines.extend(
        [
            "",
            "### Score breakdown",
            "",
            "| Model | Value | Buyer | Cost | Market | Revenue | Simplicity |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for candidate in candidates:
        scores = candidate.get("scores") if isinstance(candidate.get("scores"), dict) else {}
        lines.append(
            f"| {cell(candidate.get('name'))} | {cell(scores.get('value_alignment'))}/5 | "
            f"{cell(scores.get('buyer_fit'))}/5 | {cell(scores.get('cost_alignment'))}/5 | "
            f"{cell(scores.get('market_evidence'))}/5 | {cell(scores.get('revenue_quality'))}/5 | "
            f"{cell(scores.get('simplicity'))}/5 |"
        )

    lines.extend(
        [
            "",
            "## Lifetime decision",
            "",
            f"> **{inline(lifetime.get('verdict'))}:** {inline(lifetime.get('reason'))}",
            "",
            f"**Evaluated candidate:** {inline(lifetime.get('candidate_name'))}  ",
            f"**Adjusted score:** {inline(lifetime.get('score'))}/100",
            "",
        ]
    )
    lifetime_candidate = next(
        (candidate for candidate in candidates if candidate.get("model_type") == "lifetime"), None
    )
    if lifetime_candidate:
        lifetime_guardrails = (
            lifetime_candidate.get("guardrails")
            if isinstance(lifetime_candidate.get("guardrails"), dict)
            else {}
        )
        lines.extend(
            [
                f"- **Recurring-cost exposure:** {inline(lifetime_guardrails.get('recurring_cost_exposure'))}",
                f"- **Perpetual support burden:** {inline(lifetime_guardrails.get('lifetime_support_burden'))}",
                f"- **Cost coverage:** {inline(lifetime_guardrails.get('cost_coverage'))}",
                f"- **Required cap:** {inline(lifetime_guardrails.get('usage_cap'))}",
                "",
                "### Lifetime risks",
                "",
                *bullets(lifetime_candidate.get("risks"), "No lifetime-specific risks were recorded."),
                "",
            ]
        )

    lines.extend(
        [
            "## Competitor pricing benchmark",
            "",
            "| Product | Model | Value metric | Visible plans | Free/trial | Checked |",
            "|---|---|---|---|---|---|",
        ]
    )
    if competitors:
        for competitor in competitors:
            plans = competitor.get("plans", [])
            rendered_plans = []
            if isinstance(plans, list):
                for plan in plans:
                    if isinstance(plan, dict):
                        rendered_plans.append(
                            f"{inline(plan.get('name'))}: {inline(plan.get('display_price'))}"
                        )
            free_trial = f"{inline(competitor.get('free_option'))}; {inline(competitor.get('trial'))}"
            lines.append(
                f"| {link(competitor.get('name'), competitor.get('pricing_url'))} | "
                f"{cell(competitor.get('monetization_model'))} | {cell(competitor.get('value_metric'))} | "
                f"{cell('; '.join(rendered_plans))} | {cell(free_trial)} | {cell(competitor.get('checked_at'))} |"
            )
    else:
        lines.append("| — | No current benchmark supplied | — | — | — | — |")

    lines.extend(["", "### Market findings", "", *bullets(analysis.get("market_findings"), "No market findings supplied."), ""])

    lines.extend(
        [
            "## Value metric and upgrade path",
            "",
            f"**Recommended metric:** {inline(value_metric.get('recommended'))}",
            "",
            f"**Why:** {inline(value_metric.get('rationale'))}",
            "",
            f"**Confidence:** {inline(value_metric.get('confidence'))}",
            "",
            f"**Alternatives to validate:** {joined(value_metric.get('alternatives'))}",
            "",
            "## Pricing-page direction",
            "",
        ]
    )
    copy = analysis.get("pricing_page_copy") if isinstance(analysis.get("pricing_page_copy"), dict) else {}
    lines.extend(
        [
            f"### {inline(copy.get('headline'))}",
            "",
            inline(copy.get("subheadline")),
            "",
            f"**Recommended-plan badge:** {inline(copy.get('recommended_badge'))}",
            "",
            "### Questions the page must answer",
            "",
            *bullets(copy.get("faq_points"), "No pricing-page FAQ guidance supplied."),
            "",
            "## Fourteen-day pricing validation roadmap",
            "",
            "| Day | Hypothesis | Segment | Action | Metric | Decision rule |",
            "|---:|---|---|---|---|---|",
        ]
    )
    roadmap = analysis.get("roadmap", [])
    if isinstance(roadmap, list) and roadmap:
        for day in roadmap:
            if not isinstance(day, dict):
                continue
            lines.append(
                f"| {cell(day.get('day'))} | {cell(day.get('hypothesis'))} | {cell(day.get('segment'))} | "
                f"{cell(day.get('action'))} | {cell(day.get('metric'))} | {cell(day.get('decision_rule'))} |"
            )
    else:
        lines.append("| — | No roadmap supplied | — | — | — | — |")

    lines.extend(["", "## Evidence sources", ""])
    if sources:
        for source in sources:
            lines.append(
                f"- **{link(source.get('title'), source.get('url'))}** · {inline(source.get('kind'))} · "
                f"checked {inline(source.get('checked_at'))} — {inline(source.get('note'))}"
            )
    else:
        lines.append("- No direct evidence sources were supplied.")

    lines.extend(["", "## Limitations and unknowns", "", *bullets(analysis.get("limitations"), "No limitations were recorded.")])
    warnings = analysis.get("quality_warnings", [])
    if isinstance(warnings, list) and warnings:
        lines.extend(["", "### Quality warnings", "", *bullets(warnings, "No warnings.")])

    lines.extend(
        [
            "",
            "---",
            "",
            "Generated by `$startup-pricing-lab`. Prices are evidence-backed hypotheses, not guarantees of willingness to pay, conversion, margin, or revenue.",
            "",
        ]
    )
    return "\n".join(lines)


def write_roadmap(path: Path, analysis: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["day", "hypothesis", "segment", "action", "asset", "metric", "decision_rule"]
        )
        roadmap = analysis.get("roadmap", [])
        if not isinstance(roadmap, list):
            return
        for day in roadmap:
            if not isinstance(day, dict):
                continue
            writer.writerow(
                [
                    day.get("day", ""),
                    day.get("hypothesis", ""),
                    day.get("segment", ""),
                    day.get("action", ""),
                    day.get("asset", ""),
                    day.get("metric", ""),
                    day.get("decision_rule", ""),
                ]
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Scored pricing analysis JSON")
    parser.add_argument("output", type=Path, help="Markdown report path")
    parser.add_argument("--csv", type=Path, help="Optional validation roadmap CSV path")
    args = parser.parse_args()

    analysis = load_object(args.input)
    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_report(analysis), encoding="utf-8")
    print(f"Created report: {output}")

    if args.csv:
        csv_path = args.csv.expanduser().resolve()
        write_roadmap(csv_path, analysis)
        print(f"Created roadmap: {csv_path}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, json.JSONDecodeError, OSError) as error:
        raise SystemExit(f"Error: {error}") from error
