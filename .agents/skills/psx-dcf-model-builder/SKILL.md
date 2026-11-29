---
name: psx-dcf-model-builder
description: "Use for PSX dcf model builder. An inspectable cash-flow valuation build."
---

# Dcf Model Builder

Apply the [PSX evidence rules](../psx-equity-research/evidence.md).

Use the [checkout methodology](../../../docs/numerical-models-v1.md).

For industrials project revenue, margin, tax, reinvestment and working capital from dated inputs. Discount FCFF at nominal PKR WACC or FCFE at nominal PKR cost of equity. For perpetual growth require discount rate above growth. Show annual flows, terminal share of value, equity bridge, diluted shares, PKR per share, spot date and reverse-implied assumption. For banks use a justified equity method.

Return the requested artifact with a dated source register and any unresolved inputs.

## Local outputs

- [Dcf Model Builder template](../../../docs/psx-workflows/templates.md#dcf-model-builder)

Use the [offline analyst tools](../../../docs/psx-workflows/README.md) for supported calculations and XLSX operations.
