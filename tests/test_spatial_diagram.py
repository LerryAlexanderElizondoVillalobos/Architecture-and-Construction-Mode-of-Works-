import json
from pathlib import Path

from laev_architectural.spatial_diagram import load_model, make_dxf, make_svg

ROOT = Path(__file__).resolve().parents[1]


def test_45hc_zoning_model_and_exports(tmp_path):
    model = load_model(ROOT / "projects/45hc-single-occupant/design-decisions.json")
    svg = tmp_path / "plan.svg"
    dxf = tmp_path / "plan.dxf"
    make_svg(model, svg)
    make_dxf(model, dxf)
    assert "<svg" in svg.read_text(encoding="utf-8")
    assert "SECTION" in dxf.read_text(encoding="ascii")
    assert len(model["longitudinal_zones"]) == 4


def test_zone_lengths_match_clear_length():
    model = json.loads((ROOT / "projects/45hc-single-occupant/design-decisions.json").read_text())
    assert round(sum(z["length_m"] for z in model["longitudinal_zones"]), 2) == model["planning_envelope_m"]["modeled_clear_length"]
