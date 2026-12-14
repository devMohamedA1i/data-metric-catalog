"""Semantic metric catalog: YAML registry compiled to SQL and docs."""

from __future__ import annotations

import json
import re

NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
DANGEROUS = re.compile(r";|--|/\*", re.I)


def load_catalog(path):
    import yaml

    with open(path, encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict) or "metrics" not in data:
        raise ValueError("catalog must be a mapping with a metrics list")
    return validate_catalog(data["metrics"])


def validate_catalog(metrics):
    seen = set()
    problems = []
    for i, metric in enumerate(metrics or []):
        name = str(metric.get("name", ""))
        if not NAME_RE.match(name):
            problems.append(f"metric {i}: invalid name {name!r}")
        if name in seen:
            problems.append(f"metric {i}: duplicate name {name}")
        seen.add(name)
        expression = str(metric.get("expression", "")).strip()
        if not expression:
            problems.append(f"metric {i} ({name}): missing expression")
        elif DANGEROUS.search(expression):
            problems.append(f"metric {i} ({name}): dangerous token in expression")
        if not metric.get("description"):
            problems.append(f"metric {i} ({name}): missing description")
    if problems:
        raise ValueError("; ".join(problems))
    return list(metrics or [])


def compile_sql(metrics, table=None):
    out = {}
    for metric in metrics or []:
        expr = str(metric["expression"])
        if table:
            expr = expr.replace("{table}", table)
        out[metric["name"]] = expr
    return out


def to_json(metrics, table=None):
    return json.dumps(
        {
            "metrics": [
                {
                    "name": m["name"],
                    "description": m.get("description", ""),
                    "unit": m.get("unit", ""),
                    "owner": m.get("owner", ""),
                    "sql": compile_sql([m], table)[m["name"]],
                }
                for m in metrics or []
            ]
        },
        indent=2,
    )


def render_markdown(metrics, table=None):
    lines = ["| Metric | Description | Unit | Owner | SQL |", "|---|---|---|---|---|"]
    compiled = compile_sql(metrics, table)
    for metric in metrics or []:
        sql = compiled[metric["name"]].replace("|", "\\|")
        desc = str(metric.get("description", "")).replace("|", "\\|")
        lines.append(
            f"| `{metric['name']}` | {desc} | {metric.get('unit', '')} | "
            f"{metric.get('owner', '')} | `{sql}` |"
        )
    return "\n".join(lines) + "\n"
