# Analysis Schema

Create one JSON object with the following structure before running the bundled scripts. Use JSON `null` for unavailable numeric values rather than inventing them.

```json
{
  "schema_version": 1,
  "generated_at": "2026-07-19",
  "mode": "standard",
  "product": {
    "name": "Example",
    "url": "https://example.com",
    "summary": "A concise factual product description.",
    "stage": "public beta",
    "primary_user": "Independent software founders",
    "economic_buyer": "The founder",
    "core_outcome": "Turn raw customer feedback into a prioritized product plan.",
    "delivery_type": "hosted-saas",
    "value_frequency": "recurring",
    "geography": "English-speaking markets",
    "currency": "USD",
    "current_pricing": "No paid plan"
  },
  "assumptions": [
    "No transaction or churn data was supplied, so all prices are validation hypotheses."
  ],
  "cost_profile": {
    "upfront_cost_per_customer": null,
    "recurring_cost_per_customer_month": null,
    "variable_cost_driver": "LLM inference and stored documents",
    "cost_confidence": "unknown",
    "notes": [
      "Measure inference cost before enabling an uncapped plan."
    ]
  },
  "evidence_sources": [
    {
      "title": "Product page",
      "url": "https://example.com",
      "kind": "product",
      "checked_at": "2026-07-19",
      "note": "Defines the target user and recurring workflow."
    }
  ],
  "competitors": [
    {
      "name": "Comparable Product",
      "url": "https://competitor.example",
      "pricing_url": "https://competitor.example/pricing",
      "checked_at": "2026-07-19",
      "target_segment": "Small product teams",
      "monetization_model": "tiered subscription",
      "value_metric": "workspace and usage",
      "currency": "USD",
      "free_option": "Limited free plan",
      "trial": "14 days",
      "plans": [
        {
          "name": "Pro",
          "display_price": "$29/month",
          "numeric_price": 29,
          "interval": "month",
          "unit": "workspace",
          "notes": "Monthly billing; usage limits apply."
        }
      ],
      "notes": "Official pricing page shows a recurring model tied to usage limits."
    }
  ],
  "market_findings": [
    "Comparable products use recurring plans because the workflow and service costs continue."
  ],
  "value_metric": {
    "recommended": "active workspace with included monthly usage",
    "alternatives": ["credits", "per seat"],
    "rationale": "Workspace access captures baseline value while usage limits protect variable costs.",
    "confidence": "medium"
  },
  "candidates": [
    {
      "name": "Monthly subscription with annual option",
      "model_type": "subscription",
      "billing_structure": "Flat tiers with included monthly usage",
      "rationale": "Value and service costs recur, while customers need a predictable bill.",
      "evidence_urls": [
        "https://competitor.example/pricing",
        "https://example.com"
      ],
      "scores": {
        "value_alignment": 5,
        "buyer_fit": 4,
        "cost_alignment": 5,
        "market_evidence": 4,
        "revenue_quality": 5,
        "simplicity": 4
      },
      "guardrails": {
        "recurring_cost_exposure": "low",
        "lifetime_support_burden": "low",
        "cost_coverage": "yes",
        "metering_feasible": "yes",
        "usage_cap": "Included monthly usage with paid upgrade",
        "disqualifiers": []
      },
      "pricing": {
        "currency": "USD",
        "value_metric": "workspace with included monthly usage",
        "low_hypothesis": 19,
        "base_hypothesis": 29,
        "high_hypothesis": 49,
        "billing_unit": "workspace/month",
        "annual_discount_percent": 20,
        "trial": "14-day trial without requiring a free forever plan",
        "free_plan": "No initial free plan; validate a limited free tier later",
        "tiers": [
          {
            "name": "Starter",
            "target_segment": "Solo founders validating one product",
            "display_price": "$19/month",
            "numeric_price": 19,
            "billing_interval": "month",
            "price_unit": "workspace",
            "included": ["One workspace", "Core analysis workflow"],
            "limits": "Capped monthly analysis volume",
            "upgrade_trigger": "More projects or higher monthly usage"
          },
          {
            "name": "Pro",
            "target_segment": "Small product teams",
            "display_price": "$49/month",
            "numeric_price": 49,
            "billing_interval": "month",
            "price_unit": "workspace",
            "included": ["Multiple projects", "Higher usage", "Team collaboration"],
            "limits": "Higher capped monthly analysis volume",
            "upgrade_trigger": "Team, security, or volume requirements"
          }
        ]
      },
      "risks": [
        "The base price remains unvalidated without real checkout or paid-pilot evidence."
      ]
    },
    {
      "name": "Capped lifetime founding offer",
      "model_type": "lifetime",
      "billing_structure": "One-time payment with strict usage and customer caps",
      "rationale": "Could fund early validation but conflicts with ongoing service costs.",
      "evidence_urls": ["https://example.com"],
      "scores": {
        "value_alignment": 2,
        "buyer_fit": 4,
        "cost_alignment": 1,
        "market_evidence": 1,
        "revenue_quality": 1,
        "simplicity": 5
      },
      "guardrails": {
        "recurring_cost_exposure": "high",
        "lifetime_support_burden": "high",
        "cost_coverage": "unknown",
        "metering_feasible": "yes",
        "usage_cap": "Not yet defined",
        "disqualifiers": ["Uncapped recurring inference and support exposure"]
      },
      "pricing": {
        "currency": "USD",
        "value_metric": "capped account",
        "low_hypothesis": 149,
        "base_hypothesis": 249,
        "high_hypothesis": 399,
        "billing_unit": "one-time",
        "annual_discount_percent": null,
        "trial": "Not applicable",
        "free_plan": "Not applicable",
        "tiers": [
          {
            "name": "Founding Lifetime",
            "target_segment": "A limited number of design partners",
            "display_price": "$249 one-time",
            "numeric_price": 249,
            "billing_interval": "one-time",
            "price_unit": "account",
            "included": ["Core product access"],
            "limits": "Must cap customers, usage, support, and future features",
            "upgrade_trigger": "Additional usage moves to a recurring plan"
          }
        ]
      },
      "risks": [
        "Revenue ends while inference, storage, and support obligations continue."
      ]
    }
  ],
  "pricing_page_copy": {
    "headline": "Pricing that grows with the work you validate",
    "subheadline": "Start with one workspace and upgrade when your team or usage grows.",
    "recommended_badge": "Best for active teams",
    "faq_points": [
      "Explain what counts toward usage.",
      "Explain annual billing and cancellation clearly.",
      "State that taxes may apply."
    ]
  },
  "roadmap": [
    {
      "day": 1,
      "hypothesis": "The proposed value metric matches how buyers describe value.",
      "segment": "Primary economic buyer",
      "action": "Review five recent customer or prospect conversations for value language.",
      "asset": "Value-metric interview guide",
      "metric": "Repeated buyer language and budget unit",
      "decision_rule": "Keep the metric only if buyers understand it without explanation; otherwise test the strongest alternative."
    }
  ],
  "limitations": [
    "Public competitor pricing cannot establish willingness to pay for this startup."
  ]
}
```

## Required candidate scores

Provide each factor as an integer from 0 to 5. The scoring script computes:

```text
value_alignment  × 5 = 25 points
buyer_fit        × 4 = 20 points
cost_alignment   × 4 = 20 points
market_evidence  × 3 = 15 points
revenue_quality  × 2 = 10 points
simplicity       × 2 = 10 points
```

Do not add `raw_score`, `adjusted_score`, `status`, `rank`, `recommendation`, `confidence`, or `lifetime_verdict` manually. The scoring script replaces those fields.

## Allowed values

### Mode

- `quick`
- `standard`
- `deep`
- `audit`
- `pre-launch`
- `lifetime-check`

### Delivery type

- `hosted-saas`
- `api`
- `local-software`
- `mobile-app`
- `digital-product`
- `service`
- `marketplace`
- `open-source-commercial`
- `other`

### Value frequency

- `one-time`
- `occasional`
- `recurring`
- `continuous`
- `unknown`

### Candidate model type

- `subscription`
- `per-seat`
- `one-time`
- `lifetime`
- `usage-based`
- `credits`
- `freemium`
- `hybrid`
- `outcome-based`
- `other`

### Guardrails

Use `low`, `medium`, `high`, or `unknown` for cost exposure and support burden. Use `yes`, `no`, or `unknown` for cost coverage and metering feasibility.

## Automatic lifetime guardrails

The scoring script:

- rejects lifetime candidates with explicit disqualifiers
- rejects lifetime candidates with `high` recurring-cost exposure
- rejects lifetime candidates with `high` lifetime support burden
- rejects lifetime candidates when `cost_coverage` is `no`
- penalizes `medium` or `unknown` recurring-cost exposure
- requires a positive one-time price hypothesis

The result is one of `VIABLE`, `LIMITED_TEST`, `NOT_RECOMMENDED`, or `INSUFFICIENT_EVIDENCE`.

## Evidence rules

- Use absolute `https://` or `http://` URLs.
- Use ISO dates (`YYYY-MM-DD`).
- Source every competitor price from its official pricing or billing page whenever possible.
- Use `null` for unavailable numeric prices and preserve the displayed text such as `Contact sales`.
- Do not use a competitor price as proof of willingness to pay.
- Record contradictory or inaccessible pricing in `notes` and `limitations`.
- Include exactly fourteen roadmap days for `standard`, `deep`, `audit`, `pre-launch`, and `lifetime-check` modes. Quick mode may include seven to fourteen days.
