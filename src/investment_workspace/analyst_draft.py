"""Read-only PSX analyst simulations. Run with python -m investment_workspace.analyst_draft INPUT."""
import argparse
from decimal import Decimal
import re
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class Fact(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    value: Decimal | None
    unit: str
    source: str = Field(min_length=1)
    published: AwareDatetime
    period: str = Field(min_length=1)
    basis: str = Field(min_length=1)


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workflow: Literal["bank-preview", "post-result", "industrial-dcf", "cash-offer", "liquidity",
                      "quarter-bridge", "industrial-comps", "dcf-sensitivity", "financial-normalization"]
    cutoff: AwareDatetime
    facts: dict[str, Fact]
    # Required for a cumulative quarter bridge, e.g. FY2026/2QYTD and FY2026/1QYTD.
    cumulative_period: str | None = None
    preceding_period: str | None = None

    @model_validator(mode="after")
    def check_cutoff(self):
        if any(f.published > self.cutoff for f in self.facts.values()):
            raise ValueError("post-cutoff evidence")
        return self


def evaluate(request):
    facts = request.facts
    used = set()
    missing = set()

    def get(name, unit):
        used.add(name)
        fact = facts.get(name)
        if fact and fact.unit != unit:
            raise ValueError(f"{name} requires {unit}")
        if fact is None or fact.value is None:
            missing.add(name)
            return None
        return fact.value

    def ratio(a, b):
        if b is not None and b <= 0:
            raise ValueError("positive denominator required")
        return None if a is None or b is None else a / b

    def present(*values):
        return all(v is not None for v in values)

    if request.workflow in {"bank-preview", "post-result"}:
        names = ("spread", "fees", "provisions", "costs", "tax")
        spread, fees, provisions, costs, tax = amounts = [get(k, "PKRm") for k in names]
        shares = get("shares", "million shares")
        bar = get("house_eps", "PKR/share")
        scopes = {(facts[k].period, facts[k].basis) for k in used if k in facts}
        if len(scopes) > 1:
            raise ValueError("incompatible reporting periods or accounting bases")
        pat = spread + fees - provisions - costs - tax if present(*amounts) else None
        eps = ratio(pat, shares)
        out = {"attributable_PAT_PKRm": pat, "EPS_PKR": eps,
               "difference_to_house_PKR": eps - bar if present(eps, bar) else None}
        if request.workflow == "post-result":
            estimate = get("forecast_pat", "PKRm")
            if "forecast_pat" in facts and scopes and (facts["forecast_pat"].period, facts["forecast_pat"].basis) not in scopes:
                raise ValueError("incompatible forecast period or basis")
            if "forecast_pat" in facts and any(
                facts["forecast_pat"].published >= facts[name].published for name in names if name in facts
            ):
                raise ValueError("forecast must precede the actual release")
            out["actual_less_forecast_PAT_PKRm"] = pat - estimate if present(pat, estimate) else None
            if any("forecast_" + k in facts for k in names):
                deltas = {}
                for name, actual, sign in zip(names, amounts, (1, 1, -1, -1, -1)):
                    key = "forecast_" + name
                    forecast = get(key, "PKRm")
                    if key in facts and name in facts:
                        if (facts[key].period, facts[key].basis) != (facts[name].period, facts[name].basis):
                            raise ValueError("incompatible driver estimate")
                        if facts[key].published >= facts[name].published:
                            raise ValueError("driver estimate must precede release")
                    deltas[name] = sign * (actual-forecast) if present(actual, forecast) else None
                out["signed_driver_variances_PKRm"] = deltas
                variance = out["actual_less_forecast_PAT_PKRm"]
                if present(variance, *deltas.values()) and sum(deltas.values()) != variance:
                    raise ValueError("driver variances do not reconcile to PAT variance")
    elif request.workflow == "financial-normalization":
        filed = get("reported_attributable_pat", "PKRm")
        adjustment = get("signed_pretax_adjustment", "PKRm")
        tax_effect = get("signed_tax_effect_on_pat", "PKRm")
        shares = get("weighted_shares", "million shares")
        if len({(f.basis, f.period) for f in facts.values()}) > 1:
            raise ValueError("inconsistent normalization scope")
        normalized = filed + adjustment + tax_effect if present(filed, adjustment, tax_effect) else None
        out = {"normalized_PAT_PKRm": normalized, "normalized_EPS_PKR": ratio(normalized, shares)}
    elif request.workflow == "quarter-bridge":
        current = get("current_cumulative_pat", "PKRm")
        prior = get("preceding_cumulative_pat", "PKRm")
        periods = (request.cumulative_period, request.preceding_period)
        matches = [re.fullmatch(r"(FY[0-9]{4})/([1-4])QYTD", p or "") for p in periods]
        if not all(matches) or matches[0][1] != matches[1][1] or int(matches[0][2]) != int(matches[1][2]) + 1:
            raise ValueError("adjacent cumulative fiscal periods required")
        for name, period in zip(("current_cumulative_pat", "preceding_cumulative_pat"), periods):
            if name in facts and facts[name].period != period:
                raise ValueError("filing period mismatch")
        if len({f.basis for f in facts.values()}) > 1:
            raise ValueError("inconsistent statement basis")
        out = {"quarter_PAT_PKRm": current-prior if present(current, prior) else None}
    elif request.workflow == "industrial-comps":
        ebitda, multiple = get("target_ebitda", "PKRm"), get("peer_EV_EBITDA", "multiple")
        debt, claims = get("net_debt", "PKRm"), get("other_claims", "PKRm")
        shares = get("shares", "million shares")
        ev = ebitda * multiple if present(ebitda, multiple) and min(ebitda, multiple) > 0 else None
        equity = ev-debt-claims if present(ev, debt, claims) else None
        out = {"EV_PKRm": ev, "equity_PKRm": equity, "value_PKR_per_share": ratio(equity, shares)}
    elif request.workflow in {"industrial-dcf", "dcf-sensitivity"}:
        flow = get("year_one_fcff", "PKRm")
        rate, growth = get("wacc", "fraction"), get("growth", "fraction")
        debt, claims = get("net_debt", "PKRm"), get("other_claims", "PKRm")
        shares, spot = get("shares", "million shares"), get("spot", "PKR/share")
        if present(rate, growth) and (rate <= growth or growth <= -1):
            raise ValueError("perpetuity requires WACC > growth > -100%")
        terminal = flow * (1 + growth) / (rate - growth) if present(flow, rate, growth) else None
        ev = (terminal + flow) / (1 + rate) if terminal is not None else None
        equity = ev - debt - claims if present(ev, debt, claims) else None
        price = ratio(equity, shares)
        multiple = ratio(price, spot)
        out = {"terminal_EV_PKRm": terminal, "EV_PKRm": ev, "equity_PKRm": equity,
               "value_PKR_per_share": price, "upside_fraction": multiple - 1 if multiple is not None else None}
        if request.workflow == "dcf-sensitivity":
            stress = get("stress_wacc", "fraction")
            stress_growth = get("stress_growth", "fraction")
            grid = []
            for r in [rate, stress]:
                for g in [growth, stress_growth]:
                    if present(r, g) and (r <= g or g <= -1):
                        raise ValueError("inadmissible sensitivity assumptions")
                    value = flow/(r-g)-debt-claims if present(flow,r,g,debt,claims) else None
                    grid.append({"wacc": r, "growth": g, "PKR_per_share": ratio(value, shares)})
            out["sensitivity"] = grid
    elif request.workflow == "cash-offer":
        spot, offer, failure = [get(k, "PKR/share") for k in ("spot", "offer", "failure")]
        p = get("completion_probability", "fraction")
        if p is not None and not 0 <= p <= 1:
            raise ValueError("invalid completion probability")
        if present(offer, failure) and offer <= failure:
            raise ValueError("completion payoff must exceed failure payoff")
        up, down = ratio(offer, spot), ratio(failure, spot)
        out = {"completion_return": up - 1 if up is not None else None,
               "failure_return": down - 1 if down is not None else None,
               "weighted_return": p * up + (1-p) * down - 1 if present(p, up, down) else None,
               "break_even_probability": (spot-failure)/(offer-failure) if present(spot, offer, failure) else None}
    else:
        position = get("position", "PKRm")
        nav, turnover = get("portfolio_nav", "PKRm"), get("daily_turnover", "PKRm/day")
        participation, shock = get("participation", "fraction"), get("position_return", "fraction")
        if participation is not None and not 0 < participation <= 1:
            raise ValueError("participation must be in (0,1]")
        if position is not None and position < 0:
            raise ValueError("long holding value required")
        weight = ratio(position, nav)
        out = {"weight": weight, "liquidation_days": ratio(position, turnover * participation)
               if present(turnover, participation) else None,
               "portfolio_return_contribution": weight * shock if present(weight, shock) else None,
               "hedge_quantity": None}
    if extra := set(facts) - used:
        raise ValueError(f"unexpected facts: {sorted(extra)}")
    return {"workflow": request.workflow, "status": "research draft",
            "cutoff": request.cutoff.astimezone(ZoneInfo("Asia/Karachi")).isoformat(),
            "results": out, "missing": sorted(missing),
            "evidence": {k: v.model_dump(mode="json") for k, v in facts.items()}}


def main():
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(Request.model_validate_json(args.input.read_text())), default=str, indent=2))


if __name__ == "__main__":
    main()
