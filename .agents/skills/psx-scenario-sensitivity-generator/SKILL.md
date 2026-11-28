---
name: psx-scenario-sensitivity-generator
description: "Use for PSX scenario sensitivity generator. One- and two-driver breakpoints on owned scenarios."
---

# Scenario Sensitivity Generator

Apply the [PSX evidence rules](../psx-equity-research/evidence.md).

When available, use pakistan-macro-analyst for its owned inputs. Use the [checkout methodology](../../../src/investment_workspace/scenarios.py).

Hold other assumptions constant and vary a named driver across an explicitly sourced or illustrative grid. Recompute through the same model version. Show PKR/share or EPS by cell, first threshold crossing and downside mechanism. Separate what-if results from accepted forecasts.

Return the requested artifact with a dated source register and any unresolved inputs.
