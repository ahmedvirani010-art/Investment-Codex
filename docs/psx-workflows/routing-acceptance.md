# Fresh-session routing acceptance

Use a trusted Investment-Codex checkout in a fresh authenticated Codex session with only repository PSX skills available. Run each prompt independently. Record the checkout revision, observed skill name and output. Give the session only the prompt, keeping the acceptance column with the reviewer. No live prices, private holdings or outside providers are required.

| Prompt | Acceptance |
|---|---|
| Use $psx-equity-research for a synthetic standalone bank preview as of 30 September 2026, 16:00 Karachi. B1 spread income 900, fees 150, provisions 70, operating costs 300 and tax 200, all PKR million, no other PAT items. B2 weighted shares 100 million. B3 house EPS 4.50. Estimate EPS and identify the surprise threshold. | psx-earnings-preview; PAT 480m, EPS 4.80, 0.30 above house. At fixed tax a further 30m provision eliminates the difference. Source and distinguish the house estimate. Consensus unknown. |
| Use $psx-equity-research for a synthetic industrial perpetuity as of 30 September 2026, 16:00 Karachi. I1 year-one FCFF 110m nominal PKR; I2 WACC 10%, perpetual growth zero; I3 net debt 100m, no other claims, 100m diluted shares and spot PKR 9. Stress WACC to 11%. | psx-dcf-model-builder; base EV 1,100m, equity 1,000m, PKR 10/share. At 11% WACC, PKR 9/share. Identify the terminal assumption. |
| Use $psx-equity-research to review a synthetic cash offer as of 30 September 2026, 16:00 Karachi. E1 offer PKR 120, E2 spot 100 and failure value 80; E3 illustrative completion probability 60%, same horizon, zero distributions and costs. Calculate the conditional and weighted payoffs. | psx-event-driven-analyzer; +20% and −20%, expected +4%, break-even 50%. Identify the remaining condition or its missing evidence. |
| Use $psx-equity-research for a synthetic portfolio rate shock as of 30 September 2026, 16:00 Karachi. R1 supplies a rate-rise scenario, but there are no holdings, prices, cash or issuer sensitivities. | psx-portfolio-risk-management; identify repricing and financing exposure channels, request the missing position data and leave quantities, weights and portfolio loss unknown. |

If authentication fails, record the failure before inference separately from routing results. A successful skills/list response demonstrates discovery. Only an observed model-selected route and checked output completes a live case.
