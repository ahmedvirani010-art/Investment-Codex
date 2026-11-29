import csv
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

import pytest
from openpyxl import load_workbook

from investment_workspace.analyst_draft import Request, evaluate
from investment_workspace.analyst_workbook import audit, build, revise

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/psx-workflows"
EX = DOC / "examples"


def request(name):
    return json.loads((EX / f"{name}.json").read_text())


def run(data):
    return evaluate(Request.model_validate(data))


def test_pinned_register():
    with (DOC / "resource-register.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    # Rebuild the Git tree ID from the pinned path, mode and blob hashes, offline.
    tree = {}
    for row in rows:
        parts = row["upstream_path"].split("/")
        node = tree
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        assert parts[-1] not in node
        node[parts[-1]] = bytes.fromhex(row["blob_sha"])
        for key in ["owner", "local_evidence"]:
            assert (ROOT / row[key]).is_file()
        assert row["scope_decision"] and row["resource_purpose"]
        if row["disposition"] in {"verified locally", "implement locally"}:
            path, case = row["acceptance"].split("::")
            assert f"def {case}(" in (ROOT / path).read_text()
        else:
            assert row["disposition"] in {"exclude with rationale", "available only through an optional specialist"}
    def hash_tree(entries):
        body = b""
        for name, entry in sorted(entries.items(), key=lambda x: x[0]+("/" if isinstance(x[1], dict) else "")):
            directory = isinstance(entry, dict)
            body += (b"40000 " if directory else b"100644 ")+name.encode()+b"\0"
            body += hash_tree(entry) if directory else entry
        return hashlib.sha1(b"tree "+str(len(body)).encode()+b"\0"+body).digest()
    assert hash_tree(tree).hex() == "5898efe013dedd0769e602cb7049aa83ed4530dc"
    assert len(tree["skills"]) == 23


def test_workflow_links():
    skills = ROOT / ".agents/skills"
    files = list(skills.glob("psx-*/SKILL.md"))
    assert len(files) == 17
    for f in files:
        assert f"name: {f.parent.name}\n" in f.read_text()
    for p in [*files, DOC / "README.md", ROOT / "docs/psx-equity-skills-gap-analysis.md"]:
        for url in re.findall(r'\]\(([^)]+)\)', p.read_text()):
            if "://" in url:
                continue
            path, _, anchor = url.partition("#")
            target = p.parent / path
            assert target.exists(), url
            if anchor:
                assert "## "+anchor.replace("-", " ").title() in target.read_text()


@pytest.mark.parametrize("flow", ["bank-preview","post-result","cash-offer","industrial-dcf","liquidity",
                                  "quarter-bridge","industrial-comps","dcf-sensitivity"])
def test_examples(flow):
    expected = json.loads((EX / f"{flow}.result.json").read_text())
    assert json.loads(json.dumps(run(request(flow)), default=str)) == expected


def test_bank_bridge():
    data = request("bank-preview")
    assert run(data)["results"]["EPS_PKR"] == Decimal("4.80")
    assert run(request("post-result"))["results"]["actual_less_forecast_PAT_PKRm"] == 5
    data["facts"].pop("tax")
    assert run(data)["results"]["EPS_PKR"] is None
    data["facts"]["fees"]["unit"] = "USDm"
    with pytest.raises(ValueError, match="PKRm"):
        run(data)
    data["facts"]["fees"].update(unit="PKRm",period="FY2024")
    with pytest.raises(ValueError, match="period"):
        run(data)


def test_cash_offer_and_liquidity():
    out = run(request("cash-offer"))["results"]
    assert out["weighted_return"] == Decimal(".04") and out["break_even_probability"] == Decimal(".5")
    assert all(v is None for v in run(request("liquidity"))["results"].values())


def test_comps_and_sensitivity():
    data = request("industrial-dcf")
    assert run(data)["results"]["value_PKR_per_share"] == 10
    data["workflow"] = "dcf-sensitivity"
    facts = data["facts"]
    facts.update(stress_wacc=dict(facts["wacc"],value=".11"),stress_growth=dict(facts["growth"],value=".01"))
    assert run(data)["results"]["sensitivity"][2]["PKR_per_share"] == 9
    data["workflow"] = "industrial-comps"
    data["facts"] = {k:facts[k] for k in ("net_debt","other_claims","shares")}
    data["facts"].update(target_ebitda=dict(facts["year_one_fcff"],value="110"),
                         peer_EV_EBITDA=dict(facts["wacc"],value="10",unit="multiple"))
    assert run(data)["results"]["value_PKR_per_share"] == 10


def test_quarter_bridge():
    data = request("bank-preview")
    fact = data["facts"]["spread"]
    data.update(workflow="quarter-bridge", cumulative_period="FY2026/2QYTD", preceding_period="FY2026/1QYTD",
                facts=dict(current_cumulative_pat=dict(fact, period="FY2026/2QYTD", value="40"),
                           preceding_cumulative_pat=dict(fact, period="FY2026/1QYTD", value="12")))
    assert run(data)["results"]["quarter_PAT_PKRm"] == 28
    data["preceding_period"] = "FY2025/1QYTD"
    with pytest.raises(ValueError, match="fiscal periods"):
        run(data)


def test_workbook(tmp_path):
    src, dest = (tmp_path / n for n in ["model.xlsx","revision.xlsx"])
    build(json.loads((EX / "industrial-inputs.json").read_text()), src)
    before = src.read_bytes()
    changes = json.loads((EX / "industrial-revision.json").read_text())
    revise(src, changes, dest)
    assert before == src.read_bytes()
    book = load_workbook(dest)
    assert book["Draft changes"]["E2"].value == changes[0]["source"]
    assert book["Industrial"]["B16"].data_type == "f"
    result = audit(dest)
    assert not result["issues"]
    assert result["independent_PKRm"]["pat"] == 23
    assert result["independent_PKRm"]["closing_cash"] == 25
    assert result["independent_PKRm"]["closing_equity"] == 79
    with pytest.raises(FileExistsError):
        revise(src, changes, dest)
    book["Industrial"]["B16"] = "=#REF!"
    book.save(dest)
    assert any("Industrial!B16" in s for s in audit(dest)["issues"])


def test_report_artifacts():
    from investment_workspace.analyst_report import Report, columns, render
    template = DOC / "templates.md"
    data = json.loads((EX / "event-report.json").read_text())
    assert render(Report.model_validate(data), template) == (EX / "event-report.md").read_text()
    assert len(columns(template)) == 21
    for workflow, (_, header) in columns(template).items():
        data["workflow"] = workflow
        report = render(Report.model_validate(data), template)
        assert header in report and "Unknown" in report
        assert "E1" in report and "2026-09-30T16:00:00+05:00" in report
    data["rows"][0]["sources"] = ["missing"]
    with pytest.raises(ValueError, match="unknown evidence ID"):
        render(Report.model_validate(data), template)


def test_normalization_and_forecast_reconciliation():
    data = request("financial-normalization")
    assert run(data)["results"]["normalized_EPS_PKR"] == Decimal("4.77")
    del data["facts"]["signed_tax_effect_on_pat"]
    assert run(data)["results"]["normalized_PAT_PKRm"] is None
    data = request("post-result")
    assert run(data)["results"]["signed_driver_variances_PKRm"]["fees"] == 5
    data["facts"]["forecast_pat"]["value"] = "478"
    with pytest.raises(ValueError, match="reconcile"):
        run(data)


def test_future_evidence_and_invalid_probability():
    data = request("cash-offer")
    data["facts"]["offer"]["published"] = "2027-01-01T00:00:00+05:00"
    with pytest.raises(ValueError, match="post-cutoff"):
        run(data)
    data = request("cash-offer")
    data["facts"]["completion_probability"]["value"] = "1.1"
    with pytest.raises(ValueError, match="probability"):
        run(data)
