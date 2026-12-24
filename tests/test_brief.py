import json
from pathlib import Path
from laev_architectural.brief import validate_brief

ROOT = Path(__file__).resolve().parents[1]


def test_example_brief_is_structurally_valid():
    brief = json.loads((ROOT / "examples/residential-brief.json").read_text(encoding="utf-8"))
    assert validate_brief(brief) == []


def test_missing_fields_are_reported():
    assert any("Missing top-level fields" in error for error in validate_brief({}))


def test_invalid_space_quantity_is_rejected():
    brief = {"schema_version":"0.1.0", "project":{"name":"Test"}, "building":{"levels":1}, "spaces":[{"name":"Bedroom", "quantity":0}], "constraints":[]}
    assert any("quantity" in error for error in validate_brief(brief))
