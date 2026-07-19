# Pricing Research Playbook

Use this playbook to turn public pricing evidence into testable hypotheses without pretending to know an unobserved willingness to pay.

## Start with the pricing question

Define:

- product and delivery type
- stage: idea, pre-launch, beta, early revenue, or established
- primary user and economic buyer
- core outcome and how often it occurs
- current offer, currency, and geography
- recurring and variable costs
- decision required: first price, new tiers, price increase, free plan, trial, annual option, one-time purchase, lifetime deal, usage pricing, or packaging revision

Use the user's actual unit economics when supplied. Label public observations, private inputs, and assumptions separately.

## Research comparable products

Build three groups:

1. **Direct competitors** — Solve a similar job for a similar buyer.
2. **Substitutes** — Current tools, manual work, agencies, spreadsheets, or internal workflows replaced by the product.
3. **Adjacent anchors** — Products bought from the same budget or evaluated using a similar value metric.

Search official sources using product and buyer language:

- `[competitor] pricing`
- `[competitor] plans`
- `[competitor] billing annual monthly`
- `[competitor] usage limits`
- `[competitor] credits`
- `[competitor] free trial`
- `[competitor] refund terms`
- `[category] pricing per seat`
- `[category] lifetime deal`

Prefer official pricing pages, billing documentation, plan-comparison pages, terms, product documentation, and official announcements. Use archived or third-party pages only when the official page no longer exposes the relevant historical fact, and label the limitation.

## Capture prices faithfully

For each comparable, record:

- product and source URL
- date checked
- target segment
- model: flat, tiered, per-seat, usage, credits, outcome, one-time, lifetime, freemium, or hybrid
- value metric
- displayed currency
- plan names and displayed prices
- billing interval and whether annual payment is prepaid
- included usage, seats, projects, credits, or storage
- free plan and trial
- overage or upgrade trigger
- contact-sales plans
- regional pricing, tax, or commitment caveats

Do not convert `Contact sales` into a price. Do not treat an annual price divided by twelve as a true monthly option; label it `annual commitment, monthly equivalent`.

Normalize only genuinely comparable units. For example, compare per-seat monthly prices when seat definitions and included usage are similar. Preserve the original display alongside every normalized value.

## Separate four forms of evidence

### Product evidence

What the product does, who it serves, and how value recurs.

### Market evidence

How comparable products package and charge. This establishes expectations and anchors, not demand for the startup.

### Cost evidence

Ongoing API, AI, storage, data, payment, support, service, or fulfillment cost. Use user-supplied figures when available. Otherwise mark cost magnitude and confidence as unknown.

### Demand evidence

Actual purchases, checkout completions, paid pilots, renewal behavior, lost deals, price objections, and controlled offer tests. Public likes, waitlist signups, survey enthusiasm, and competitor prices are not transaction evidence.

## Choose the value metric first

A useful value metric should:

- grow with customer value
- be understandable before purchase
- be measurable and difficult to game
- align with the buyer's existing budget or operating unit
- allow a natural upgrade path
- avoid punishing healthy product adoption

Common fits:

- **Per seat:** collaboration and role-based products where team adoption drives value.
- **Usage:** APIs, infrastructure, communication, processing, and data products where consumption tracks cost and value.
- **Credits:** variable-cost products where customers need prepaid predictability.
- **Projects or workspaces:** tools where parallel work units map to value better than seats.
- **Contacts, transactions, or revenue:** products whose value scales with a business outcome or volume.
- **Flat tier:** products with distinct segments and feature or service needs but no strong metered unit.
- **One-time access:** local tools, finite deliverables, templates, utilities, or software with limited ongoing service.

If no metric meets the criteria, prefer a simple flat offer and test the metric later.

## Evaluate monetization models

### Monthly and annual subscription

Favor when value and obligations recur. Annual pricing can improve commitment and cash flow but increases the buyer's perceived risk. Recommend an annual option only when the product can deliver ongoing value and the business can support the commitment.

### Per-seat subscription

Favor when each active user receives value and collaboration expands the account. Avoid when seat growth does not track value or encourages credential sharing.

### Usage-based or credits

Favor when consumption tracks customer value or variable cost. Reject when usage is difficult to meter, bills become surprising, or customers must ration the behavior that creates success. Consider a base fee plus included usage when pure usage pricing is too unpredictable.

### One-time purchase

Favor for local software, finite outcomes, templates, static assets, or utilities with limited ongoing cost. Define the update, support, and major-version policy.

### Lifetime deal

Treat as a financing and acquisition experiment, not free perpetual infrastructure. Evaluate:

- recurring cost per active account
- support obligation
- included future features
- usage or credit cap
- customer cap
- refund exposure
- price relative to a realistic paid duration
- risk of attracting buyers who do not match the durable ICP

Reject uncapped lifetime access when recurring AI, API, storage, data, human-service, or support cost is meaningful. When viable, cap customers and usage, define support and updates, and state that the offer is an experiment.

### Freemium or trial

Use freemium when the free product creates distribution, collaboration, data, or a natural limit that reveals paid value. Use a trial when value can be experienced in a bounded period and the paid product should not remain free indefinitely. Do not default to freemium merely to reduce acquisition friction.

## Build price hypotheses

Use multiple anchors:

- comparable official prices
- cost floor and variable-cost exposure
- buyer type and budget context
- value delivered and plausible substitute cost
- stage and proof level
- current transaction or interview evidence, when supplied

Produce a low, base, and high hypothesis only when each has a clear rationale. A price range is not a confidence interval and should not be described as one.

For each tier, define:

- target segment
- job or outcome
- price and interval
- included value
- limit or entitlement
- upgrade trigger
- support level

Prefer two or three meaningful tiers over a long feature matrix. A custom enterprise tier is appropriate only when procurement, security, service, compliance, or deployment requirements genuinely differ.

## Design validation instead of claiming certainty

Use the fourteen-day roadmap to reduce the largest uncertainties. Possible experiments include:

- review recent lost deals or pricing objections
- measure actual variable cost for representative usage
- conduct purchase-decision interviews using concrete offers
- compare two real packaging options with matched traffic
- offer paid pilots to a narrow ICP
- test monthly versus annual framing
- test a capped founding offer without promising permanent economics
- instrument checkout starts, completions, refunds, expansion, usage, and support load

Do not use universal conversion thresholds when no baseline exists. Use comparative rules such as `keep the option only if qualified purchase intent improves without materially increasing support or cost risk` and define what will be observed.

## Evidence and citation rules

- Use direct absolute URLs.
- Record the check date for every competitor pricing source.
- Cite material model and market claims near the recommendation.
- Preserve conflicting evidence.
- Mark inaccessible, regional, or ambiguous pricing as unknown.
- Do not rely on a static bundled competitor list; research the current market for every run.
- Do not quote long copyrighted passages. Paraphrase what each source proves.

## Minimum quality thresholds

For a standard analysis:

- understand product, buyer, value cadence, and delivery type
- record the cost profile or label it unknown
- benchmark at least three relevant current products; aim for five to eight
- compare at least four monetization candidates
- include a subscription candidate and a lifetime or one-time candidate
- make the lifetime verdict explicit
- source every displayed competitor price
- produce one primary recommendation and one testable alternative
- include fourteen roadmap days with decision rules
- expose assumptions, contradictions, and missing demand evidence
