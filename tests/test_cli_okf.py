"""Exercise catalog validation and search through the CLI."""

from pathlib import Path

import yaml
from typer.testing import CliRunner

from awesome_okf.cli import app

CATALOG = Path(__file__).resolve().parents[1] / "data" / "catalog.yaml"
runner = CliRunner()


def test_validate_checkout():
    result = runner.invoke(app, ["validate", "--catalog", str(CATALOG)])
    assert result.exit_code == 0, result.output
    assert "entries validated" in result.output


def test_validate_rejects_duplicate_id(tmp_path: Path):
    data = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))
    duplicate = data["entries"][0].copy()
    data["entries"].append(duplicate)
    path = tmp_path / "duplicate.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")

    result = runner.invoke(app, ["validate", "--catalog", str(path)])
    assert result.exit_code == 1
    assert "Duplicate id:" in result.output
    assert duplicate["id"] in result.output


def test_search_exit_codes():
    hit = runner.invoke(app, ["search", "myokf-cli", "--catalog", str(CATALOG)])
    assert hit.exit_code == 0, hit.output
    assert "myokf-cli" in hit.output

    miss = runner.invoke(app, ["search", "no-such-okf-resource", "--catalog", str(CATALOG)])
    assert miss.exit_code == 1
    assert "No matches" in miss.output
