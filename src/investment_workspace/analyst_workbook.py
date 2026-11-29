"""Build, revise or inspect a plain XLSX analyst copy. Never edits the input."""
import argparse
import json
import os
import re
import tempfile
from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook, load_workbook

# One-period simplified industrial model, all amounts in PKR million.
INPUTS = ("opening_cash", "opening_ppe", "opening_nwc", "opening_debt", "opening_equity",
          "sales", "cash_operating_cost", "depreciation", "interest", "tax", "capex",
          "increase_nwc", "net_borrowing", "dividends")
LINES = {
    "pat": "=B7-B8-B9-B10-B11",
    "operating_cash_flow": "=B16+B9-B13",
    "investing_cash_flow": "=-B12",
    "financing_cash_flow": "=B14-B15",
    "closing_cash": "=B2+B17+B18+B19",
    "closing_ppe": "=B3+B12-B9",
    "closing_nwc": "=B4+B13",
    "closing_debt": "=B5+B14",
    "closing_equity": "=B6+B16-B15",
    "opening_residual": "=B2+B3+B4-B5-B6",
    "closing_residual": "=B20+B21+B22-B23-B24",
}


def save_new(book, output):
    if output.suffix.lower() != ".xlsx":
        raise ValueError("output requires .xlsx")
    with tempfile.NamedTemporaryFile(dir=output.parent, suffix=".xlsx") as tmp:
        book.save(tmp.name)
        os.link(tmp.name, output)  # Atomic publish, including concurrent runs.


def numeric(value):
    amount = Decimal(str(value))
    if not amount.is_finite():
        raise ValueError("finite number required")
    return amount


def build(inputs, output):
    if set(inputs) != set(INPUTS):
        raise ValueError("supply the complete industrial input set")
    book = Workbook()
    sheet = book.active
    sheet.title = "Industrial"
    sheet.append(["Line", "PKR million", "Source ID"])
    for name in INPUTS:
        row = inputs[name]
        if not row.get("source"):
            raise ValueError(f"missing source for {name}")
        sheet.append([name, numeric(row["value"]), row["source"]])
        sheet.cell(sheet.max_row, 3).data_type = "s"
    for name, formula in LINES.items():
        sheet.append([name, formula])
    save_new(book, output)


def revise(source, changes, output):
    if source.suffix.lower() != ".xlsx" or not changes:
        raise ValueError("plain XLSX and at least one change required")
    book = load_workbook(source)
    log = book["Draft changes"] if "Draft changes" in book else book.create_sheet("Draft changes")
    header = ["Sheet", "Cell", "Old", "New", "Source ID"]
    if log.max_row == 1 and log["A1"].value is None:
        for c, field in enumerate(header, 1):
            log.cell(1, c, field)
    elif [c.value for c in log[1]] != header:
        raise ValueError("existing change log has an incompatible layout")
    seen = set()
    for change in changes:
        sheet, coord = change["sheet"], change["cell"]
        if sheet == log.title or not re.fullmatch(r"[A-Z]{1,3}[1-9][0-9]*", coord):
            raise ValueError("invalid input cell")
        cell = book[sheet][coord]
        if (sheet, coord) in seen or cell.data_type != "n" or cell.value is None:
            raise ValueError(f"require a distinct numeric input: {sheet}!{coord}")
        if numeric(cell.value) != numeric(change["old"]) or not change.get("source"):
            raise ValueError(f"stale input or missing source: {sheet}!{coord}")
        value = numeric(change["new"])
        log.append([sheet, coord, cell.value, value, change["source"]])
        log.cell(log.max_row, 1).data_type = "s"
        log.cell(log.max_row, 5).data_type = "s"
        cell.value = value
        seen.add((sheet, coord))
    save_new(book, output)


def audit(source):
    book = load_workbook(source, data_only=False)
    issues = []
    for sheet in book:
        for row in sheet.iter_rows():
            for cell in row:
                if cell.data_type == "e" or (cell.data_type == "f" and "#REF!" in cell.value):
                    issues.append(f"{sheet.title}!{cell.coordinate}: error or broken reference")
    result = {"issues": issues, "external_formulas_recalculated": False}
    if "Industrial" not in book or book["Industrial"]["A1"].value != "Line":
        return result
    sheet = book["Industrial"]
    for i, (name, formula) in enumerate(LINES.items(), 16):
        if sheet[f"A{i}"].value != name or sheet[f"B{i}"].value != formula:
            issues.append(f"Industrial!B{i}: expected {name} formula {formula}")
    try:
        amounts = []
        for i, name in enumerate(INPUTS, 2):
            if sheet[f"A{i}"].value != name:
                raise ValueError(name)
            amounts.append(numeric(sheet[f"B{i}"].value))
        cash, ppe, nwc, debt, equity, sales, cost, dep, interest, tax, capex, wc, borrow, div = amounts
    except ArithmeticError as error:
        raise ValueError("invalid industrial input") from error
    pat = sales-cost-dep-interest-tax
    closing_cash = cash+pat+dep-wc-capex+borrow-div
    closing_equity = equity+pat-div
    opening = cash+ppe+nwc-debt-equity
    closing = closing_cash+ppe+capex-dep+nwc+wc-debt-borrow-closing_equity
    result["independent_PKRm"] = dict(pat=pat, closing_cash=closing_cash, closing_equity=closing_equity,
                                      opening_residual=opening, closing_residual=closing)
    for cell, residual in (("B25", opening), ("B26", closing)):
        if residual:
            issues.append(f"Industrial!{cell}: residual {residual} PKRm")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name, fields in [("build", ["inputs", "output"]), ("revise", ["source", "changes", "output"]),
                         ("audit", ["source"])]:
        sub = commands.add_parser(name)
        for field in fields:
            sub.add_argument(field, type=Path)
    args = parser.parse_args()
    if args.action == "build":
        build(json.loads(args.inputs.read_text()), args.output)
    elif args.action == "revise":
        revise(args.source, json.loads(args.changes.read_text()), args.output)
    else:
        result = audit(args.source)
        print(json.dumps(result, default=str, indent=2))
        raise SystemExit(bool(result["issues"]))


if __name__ == "__main__":
    main()
