"""Render a PSX workflow's evidence-linked Markdown table from a JSON draft."""
import argparse
from pathlib import Path
from zoneinfo import ZoneInfo

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    locator: str = Field(min_length=1)
    published: AwareDatetime


class Observation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    values: list[str | None] = Field(min_length=4, max_length=4)
    sources: list[str]


class Report(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workflow: str
    subject: str = Field(min_length=1)
    cutoff: AwareDatetime
    period: str = Field(min_length=1)
    basis: str = Field(min_length=1)
    units: str = Field(min_length=1)
    decision: str = Field(min_length=1)
    evidence: dict[str, Citation]
    rows: list[Observation] = Field(min_length=1)
    assumptions: list[str]
    unresolved: list[str]


def columns(templates):
    result = {}
    for section in templates.read_text().split("\n## ")[1:]:
        title = section.splitlines()[0]
        header = next(line for line in section.splitlines() if line.startswith("| "))
        result[title.lower().replace(" ", "-")] = (title, header)
    return result


def cell(text):
    if text is None:
        return "Unknown"
    return " ".join(text.splitlines()).replace("|", r"\|")


def render(request, templates):
    routes = columns(templates)
    if request.workflow not in routes:
        raise ValueError("unknown PSX report workflow")
    title, header = routes[request.workflow]
    result = [f"# {title} — {request.subject}", "",
              f"{request.period} · {request.basis} · {request.units} · {request.cutoff.astimezone(ZoneInfo('Asia/Karachi')).isoformat()}",
              "", f"Decision requested: {request.decision}", "", header, "|---|---|---|---|---|"]
    for row in request.rows:
        if any(v is not None for v in row.values) and not row.sources:
            raise ValueError("sourced observations require evidence")
        if any(v is None for v in row.values) and not request.unresolved:
            raise ValueError("describe unresolved inputs")
        if set(row.sources) - request.evidence.keys():
            raise ValueError("unknown evidence ID")
        result.append("| "+" | ".join([*(cell(v) for v in row.values), cell(", ".join(row.sources))])+" |")
    for label, items in [("Assumptions",request.assumptions),("Unresolved inputs",request.unresolved)]:
        result.extend(["", f"## {label}", "", *(f"- {v}" for v in items or ["None supplied."])])
    result.extend(["","## Sources",""])
    for key, source in request.evidence.items():
        if source.published > request.cutoff:
            raise ValueError("post-cutoff evidence")
        result.append(f"- {key} — {source.locator} ({source.published.isoformat()})")
    return "\n".join(result)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--templates", type=Path, default=Path("docs/psx-workflows/templates.md"))
    args = parser.parse_args()
    print(render(Report.model_validate_json(args.input.read_text()), args.templates), end="")


if __name__ == "__main__":
    main()
