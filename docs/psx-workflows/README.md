# PSX analyst workflows

The [resource register](resource-register.tsv) pins each file in OpenAI's public-equity-investing plugin at `981b02c0c44058b595f3b4180002c3ae3c806d40`. The original checkout comparison is `d50b4c5188562a471187171fef4c0ed220cbf3d7`. A resource URL is the plugin's [pinned root](https://github.com/openai/plugins/tree/981b02c0c44058b595f3b4180002c3ae3c806d40/plugins/public-equity-investing) followed by the upstream path. Blob IDs identify original bytes. No upstream code or assets are redistributed. The [earnings-preview rights notice](https://github.com/openai/plugins/blob/981b02c0c44058b595f3b4180002c3ae3c806d40/plugins/public-equity-investing/skills/earnings-preview/LICENSE.txt) applies to the upstream package.

## Run a research draft

From the repository root, ask `$psx-equity-research` for the desired workflow, giving a cutoff and dated source material. [Templates](templates.md) define the original Markdown outputs for 21 research workflows. The router and user-context policy account for the other two. Optional PSX specialists are listed per workflow in the [owner matrix](../psx-equity-skills-gap-analysis.md). Local routes run without them. Specialist-owned watchlist persistence, portfolio writeback and relative-strength datastore updates require the designated owner.

For a reproducible calculation, copy a matching [synthetic request](examples), supply facts and run:

```sh
uv run --locked python -m investment_workspace.analyst_draft docs/psx-workflows/examples/bank-preview.json
```

The input names and units are fixed by the selected calculation. The result carries the Karachi cutoff, source IDs, period, basis, values and unknowns. In bank drafts, spread, fees, provision, operating cost and tax must comprise all attributable PAT drivers. Expenses are positive charges. The post-result estimate must be dated before release; identify this using publication timestamps. Quarterly cumulative derivations require matching issuer, fiscal year, period boundary and statement basis. Use reported diluted or weighted shares appropriate to the requested EPS measure.

The industrial DCF calculator values a single explicit annual FCFF followed by perpetual growth. Multi-year model assumptions, bank equity valuations and E&P forecasts use the existing [owned numerical engines](../numerical-models-v1.md). The cash-offer case takes terminal payoffs net of costs and inclusive of entitlements exactly once. A portfolio risk calculation covers one long holding's contribution at the supplied NAV; it does not infer hedge quantities. Unknown NAV and inputs produce unknown exposure.

## Build and audit a draft spreadsheet

Use a new output filename for each run. The analyst copy is separate from the accepted Investment-Codex workbook. The example uses PKR million, a single industrial period and explicit signed cash movements. Other assets, liabilities, OCI and capital movements are assumed absent in this simplified model.

```sh
uv run --locked python -m investment_workspace.analyst_workbook build docs/psx-workflows/examples/industrial-inputs.json /tmp/industrial.xlsx
uv run --locked python -m investment_workspace.analyst_workbook revise /tmp/industrial.xlsx docs/psx-workflows/examples/industrial-revision.json /tmp/revised.xlsx
uv run --locked python -m investment_workspace.analyst_workbook audit /tmp/revised.xlsx
```

Use plain numeric analyst XLSX input cells. The change log records the previous and new value, sheet, cell and source. Excel recalculates on opening. The audit independently recomputes the supported industrial model and identifies unexpected formulas and residuals. For other plain XLSX models its automated check reports literal reference and cell errors; an analyst must inspect the remaining checks in the model audit template. Complex Excel features, macros and unsupported drawings are outside this plain-workbook copy workflow.

## Output decisions

- Financial facts and forecasts use checkout intake, immutable source IDs and existing quarter, normalization and sector evidence rules. The lightweight drafts operate only on supplied data and never publish records.
- The industrial formula workbook, DCF, cash-offer, earnings and liquidity calculations have executable local checks. The original checkouts' Excel export and validated snapshots remain the source for portfolio and IC reporting.
- For comps, sensitivities, trade pitches and event scenarios the analyst supplies dated model inputs. Cite the peer set, equity bridge, entitlement and scenario assumptions as applicable. Other briefs, calendars, QC findings and dashboards use the workflow-specific Markdown tables or existing portfolio/IC reports. Upstream-branded PowerPoint, HTML dashboards and general banker-workbook formatting are excluded output formats.
- Use the existing watchlist and sector specialists when available. Model drafts, issuer notes and simulations remain usable with dated local evidence. External provider adapters, plugin settings and account services are excluded.

Run `uv run --locked pytest tests/test_psx_workflows.py` for numerical cases, artifact checks and pinned coverage. Full regression uses `uv run --locked pytest`.

## Render a sourced report

```sh
uv run --locked python -m investment_workspace.analyst_report docs/psx-workflows/examples/event-report.json
```

The [sample cash-offer report](examples/event-report.md) was produced by this command. Each of the 21 workflow names in the template index selects its own four-column output table. Supply the decision request, units, accounting basis, cutoff, source register, observations, assumptions and unresolved items. A missing observation renders as Unknown. A missing source ID or source published after the cutoff blocks rendering.

The same calculation command also supports [standalone quarter derivation](examples/quarter-bridge.json), [industrial peer-multiple valuation](examples/industrial-comps.json), and a [two-axis DCF sensitivity](examples/dcf-sensitivity.json). The comps input is an analyst-selected multiple. Document peer exclusions, fiscal comparability and turnover in the output template. The sensitivity output reports base and stressed cost of capital crossed with base and stressed terminal growth.

## Verification evidence

The clean Codex 0.159.2 app server returned all 17 repository skills via `skills/list`, including the router, with no separately installed PSX skills in that session. The authenticated model endpoint rejected the CLI refresh token, so the four live model-selected routes are pending. The offline results below were generated through the calculation CLI.

| Synthetic request | Local output | Observed result |
|---|---|---|
| Bank preview | [Source-stamped result](examples/bank-preview.result.json) | PKR 480m attributable PAT; EPS 4.80, or 0.30 above house. |
| Post-result | [Source-stamped result](examples/post-result.result.json) | Fees 5m above the preview with other supplied inputs unchanged; PAT 485m, or 5m above forecast. |
| Industrial DCF | [Source-stamped result](examples/industrial-dcf.result.json) | Equity 1,000m, or PKR 10/share versus spot 9. |
| Cash offer | [Source-stamped result](examples/cash-offer.result.json) | Illustrative expected return 4%; completion break-even 50%. |
| Rate shock without holdings | [Missing-input result](examples/liquidity.result.json) | Weight, liquidation time, portfolio contribution and hedge quantity all unknown. |

The resource register counts **563** upstream files. **37** have a verified local counterpart within the recorded scope, **1** maps to an optional specialist, and **525** upstream resources are excluded with a scope decision. Exclusions include individual references, branded formats, provider integrations, plugin internals and upstream-only tests. Counts measure files, not investment capabilities. The offline integrity test reconstructs the pinned Git subtree from paths and blob hashes.

The [financial normalization case](examples/financial-normalization.result.json) reconciles reported PAT of 485m, a signed pretax adjustment of −10m and tax effect of +2m to normalized PAT of 477m and EPS of 4.77. The post-result case includes a signed variance for each of the five bank drivers. When supplied together, their sum must equal actual PAT less the frozen forecast.

The [fresh-session acceptance prompts](routing-acceptance.md) include the inputs and independent review criteria for completing the live check with a normal Codex login.
