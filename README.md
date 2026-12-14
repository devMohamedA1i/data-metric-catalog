# data-metric-catalog

YAML-driven semantic metric registry that validates metric definitions and compiles them to SQL expressions and documentation tables. Built with Python for data pipelines, data quality, and analytics, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Metric definitions scattered across dashboards drift apart. This catalog keeps one YAML source of truth — name, description, unit, owner, SQL expression — and compiles it to docs or JSON for BI tools.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Validate and render Markdown docs:

```bash
data-metric-catalog render catalog.yaml --table sales
```

3. Or compile JSON for a semantic layer:

```bash
data-metric-catalog render catalog.yaml --table sales --format json
```

## Architecture

Validation enforces snake_case unique names, non-empty expressions and descriptions, and rejects dangerous tokens (`;`, `--`, `/*`). `{table}` placeholders substitute at compile time via `--table`.

## Usage

```python
from data_metric_catalog import load_catalog, compile_sql

metrics = load_catalog("catalog.yaml")
print(compile_sql(metrics, table="sales"))
```

CLI commands: `render CATALOG [--table T] [--format markdown|json] [--output FILE]` and `check CATALOG`.

## License

Apache-2.0. See [LICENSE](LICENSE).
