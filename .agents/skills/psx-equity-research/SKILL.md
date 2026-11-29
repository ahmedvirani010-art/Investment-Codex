---
name: psx-equity-research
description: "Route PSX issuer, valuation, earnings, event, thesis and portfolio research in Investment-Codex, including when external PSX specialists are unavailable."
---

# PSX equity research

Read [PSX evidence rules](evidence.md) before routing. Each local workflow works from checkout evidence or dated supplied inputs. External skill names identify optional installations. If one is missing, apply the local instructions and disclose any unavailable data.

## Local workflows

- [Catalyst Calendar](../psx-catalyst-calendar/SKILL.md) — A dated monitoring calendar across issuers.
- [Company Tearsheet](../psx-company-tearsheet/SKILL.md) — A one-page issuer snapshot.
- [Comps Valuation](../psx-comps-valuation/SKILL.md) — Peer selection and implied price range.
- [Dcf Model Builder](../psx-dcf-model-builder/SKILL.md) — An inspectable cash-flow valuation build.
- [Deck Report Qc](../psx-deck-report-qc/SKILL.md) — A finding-level review of an investment report.
- [Earnings Preview](../psx-earnings-preview/SKILL.md) — Explicit expectations and observable surprise thresholds.
- [Equity Model Update](../psx-equity-model-update/SKILL.md) — A reviewable source-to-cell revision.
- [Event Driven Analyzer](../psx-event-driven-analyzer/SKILL.md) — Conditional paths and event payoffs.
- [Initiating Coverage](../psx-initiating-coverage/SKILL.md) — A first-coverage issuer dossier.
- [Long Short Pitch](../psx-long-short-pitch/SKILL.md) — An asymmetric single-idea pitch.
- [Meeting Prep](../psx-meeting-prep/SKILL.md) — A prioritized management question brief.
- [Memo Builder](../psx-memo-builder/SKILL.md) — A formal decision memo tied to the existing IC record.
- [Model Audit Tieout](../psx-model-audit-tieout/SKILL.md) — An independent model exception ledger.
- [Portfolio Risk Management](../psx-portfolio-risk-management/SKILL.md) — Liquidity and hedge feasibility alongside portfolio risk.
- [Scenario Sensitivity Generator](../psx-scenario-sensitivity-generator/SKILL.md) — One- and two-driver breakpoints on owned scenarios.
- [Three Statement Model Builder](../psx-three-statement-model-builder/SKILL.md) — An integrated, inspectable issuer model.

## Embedded routes and fallbacks

### Earnings Deep Dive

Use psx-earnings-analyzer if installed. Match issuer, accounting scope, quarter and share basis. Derive standalone quarter from cumulative filings only on comparable bases. Bridge revenue to PAT attributable to ordinary holders and EPS. Compare dated pre-result estimate, isolate one-offs and explain revisions to future drivers.

### Economic Impact Report

Use pakistan-macro-analyst if installed. Date the policy or shock. Follow rate, FX, volume or cost through sector exposure, lag and issuer earnings line. Distinguish first-round and offsetting effects. Quantify only with sourced exposures and assumption units. Return scenario IDs, beneficiaries, exposed tickers and reversal signals.

### Financials Normalizer

Use psx-earnings-analyzer if installed. Start with filed attributable PAT. Tabulate adjustment sign, gross amount, explicit tax effect and source. Reconcile adjusted PAT to adjusted EPS using weighted-average shares. Separate consolidated and standalone figures and report unresolved restatements.

### Idea Generation

Use psx-watchlist-manager if installed. Define a dated eligible universe and benchmark; verify membership, trading status and turnover coverage. Rank only on comparable sourced inputs, with missing observations visible. Return candidate, variant hypothesis, disconfirming evidence, catalyst and research priority. Use psx-rs-trend-v2-1 for specialist RS output when available.

### Public Equity Investing

Use psx-orchestrator if installed. Select the narrowest matching route. For multi-stage requests pass sourced evidence and model versions to the next owner. Resolve index membership at the analysis date and distinguish index returns from issuer returns.

### Thesis Tracker

Use psx-watchlist-manager if installed. Start with dated thesis and prior status. For each pillar record KPI, threshold, observation and source. Mark supported, impaired or unresolved, explain the change and assign next check. Preserve prior decisions and write back only through the authorized owner.

### User Context

Use psx-orchestrator if installed. Use supplied mandate, time horizon and reporting preferences for this request. Recover holdings and assumptions from their designated owners. Do not create another profile or schedule.

## Local outputs

- [Earnings Deep Dive template](../../../docs/psx-workflows/templates.md#earnings-deep-dive)
- [Economic Impact Report template](../../../docs/psx-workflows/templates.md#economic-impact-report)
- [Financials Normalizer template](../../../docs/psx-workflows/templates.md#financials-normalizer)
- [Idea Generation template](../../../docs/psx-workflows/templates.md#idea-generation)
- [Thesis Tracker template](../../../docs/psx-workflows/templates.md#thesis-tracker)

Use the [offline analyst tools](../../../docs/psx-workflows/README.md) for supported calculations and XLSX operations.
