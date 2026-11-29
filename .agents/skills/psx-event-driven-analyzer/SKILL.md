---
name: psx-event-driven-analyzer
description: "Use for PSX event driven analyzer. Conditional paths and event payoffs."
---

# Event Driven Analyzer

Apply the [PSX evidence rules](../psx-equity-research/evidence.md).

When available, use psx-news-monitor for its owned inputs. Use the [checkout methodology](../../../src/investment_workspace/research.py).

Identify announcement, conditions, timetable, entitlement and eligibility. Build mutually exclusive completion, delay and failure paths; value each on the same horizon including entitled distributions exactly once. Calculate weighted return only with supported probabilities summing to one. State break-even odds, downside and next verifiable milestone.

Return the requested artifact with a dated source register and any unresolved inputs.

## Local outputs

- [Event Driven Analyzer template](../../../docs/psx-workflows/templates.md#event-driven-analyzer)

Use the [offline analyst tools](../../../docs/psx-workflows/README.md) for supported calculations and XLSX operations.
