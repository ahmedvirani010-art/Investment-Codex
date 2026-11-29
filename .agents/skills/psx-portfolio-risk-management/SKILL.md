---
name: psx-portfolio-risk-management
description: "Use for PSX portfolio risk management. Liquidity and hedge feasibility alongside portfolio risk."
---

# Portfolio Risk Management

Apply the [PSX evidence rules](../psx-equity-research/evidence.md).

When available, use psx-portfolio-analysis-v2 for its owned inputs. Use the [checkout methodology](../../../src/investment_workspace/portfolio.py).

Reconcile accepted holdings and cash to cutoff. With dated prices compute weights and aggregate correlated sector, FX and rate exposures. Show scenario loss and trading days using sourced turnover and stated participation. Verify dated hedge availability, basis and cost. With missing holdings provide exposure direction and missing fields only; leave weights, hedge quantities and sizing unknown.

Return the requested artifact with a dated source register and any unresolved inputs.

## Local outputs

- [Portfolio Risk Management template](../../../docs/psx-workflows/templates.md#portfolio-risk-management)

Use the [offline analyst tools](../../../docs/psx-workflows/README.md) for supported calculations and XLSX operations.
