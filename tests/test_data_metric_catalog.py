import json

import pytest

from data_metric_catalog import load_catalog, render_markdown, validate_catalog
from data_metric_catalog.cli import main

CATALOG = """
metrics:
  - name: revenue
    description: Gross recognised revenue
    unit: USD
    owner: finance
    expression: "SUM(amount) FROM {table}"
  - name: active_users
    description: Distinct active users
    unit: users
    expression: "COUNT(DISTINCT user_id) FROM {table}"
"""


def test_load_and_render(tmp_path):
    path = tmp_path / "catalog.yaml"
    path.write_text(CATALOG)
    metrics = load_catalog(path)
    md = render_markdown(metrics, table="sales")
    assert "| `revenue` |" in md
    assert "SUM(amount) FROM sales" in md


def test_validation_rejects_bad():
    with pytest.raises(ValueError):
        validate_catalog([{"name": "Bad Name", "expression": "x", "description": "d"}])
    with pytest.raises(ValueError):
        validate_catalog([{"name": "ok", "expression": "x; DROP TABLE t", "description": "d"}])


def test_cli(tmp_path, capsys):
    path = tmp_path / "catalog.yaml"
    path.write_text(CATALOG)
    assert main(["check", str(path)]) == 0
    assert '"ok": true' in capsys.readouterr().out
    assert main(["render", str(path), "--table", "sales", "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["metrics"][0]["sql"].endswith("FROM sales")
