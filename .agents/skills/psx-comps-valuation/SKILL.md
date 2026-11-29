---
name: psx-comps-valuation
description: "Use for PSX comps valuation. Peer selection and implied price range."
---

# Comps Valuation

Apply the [PSX evidence rules](../psx-equity-research/evidence.md).

When available, use sector-analysis for its owned inputs. Use the [checkout methodology](../../../docs/numerical-models-v1.md).

Record peer inclusion and exclusions by business mix, leverage, fiscal year and liquidity. Align trailing or forward periods. Use P/B and ROE for banks, EV/EBITDA for comparable industrials. Label negative or zero denominators NM. Apply peer quartiles to target metric; bridge EV to ordinary equity before dividing by diluted shares. Explain the premium or discount.

Return the requested artifact with a dated source register and any unresolved inputs.

## Local outputs

- [Comps Valuation template](../../../docs/psx-workflows/templates.md#comps-valuation)

Use the [offline analyst calculator](../../../docs/psx-workflows/README.md) with the matching synthetic JSON example as the input contract.
