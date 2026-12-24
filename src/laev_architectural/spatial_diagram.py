"""Create a schematic zoning diagram for the 45 HC project.

This is NOT a resolved architectural floor plan. It visualizes longitudinal
program zones only; it does not place partitions, doors, fixtures or furniture.
"""
from __future__ import annotations

import json
from pathlib import Path


def load_model(path: Path) -> dict:
    model = json.loads(path.read_text(encoding="utf-8"))
    zones = model["longitudinal_zones"]
    envelope = model["planning_envelope_m"]
    if abs(sum(z["length_m"] for z in zones) - envelope["modeled_clear_length"]) > 1e-6:
        raise ValueError("Zone lengths must equal modeled_clear_length")
    if any(z["length_m"] <= 0 for z in zones):
        raise ValueError("Zone lengths must be positive")
    return model


def make_svg(model: dict, output: Path) -> None:
    env = model["planning_envelope_m"]
    scale, margin, top = 90, 50, 90
    length, width = env["modeled_clear_length"], env["modeled_clear_width"]
    drawing_width = length * scale + 2 * margin
    drawing_height = width * scale + 2 * margin + 100
    x0, y0 = margin, top
    colors = ["#dce8f5", "#dcefe5", "#f4e8d5", "#e8e0f0"]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{drawing_width}" height="{drawing_height}" viewBox="0 0 {drawing_width} {drawing_height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="50" y="35" font-family="Arial" font-size="22" font-weight="bold">LAEV-CNT-45HC-001 — Schematic zoning</text>',
        '<text x="50" y="60" font-family="Arial" font-size="13" fill="#8b2d2d">SCHEMATIC ONLY — NOT A CONSTRUCTION OR PERMIT PLAN</text>',
    ]
    for i, zone in enumerate(model["longitudinal_zones"]):
        x = x0 + zone["start_m"] * scale
        w = zone["length_m"] * scale
        parts.append(f'<rect x="{x}" y="{y0}" width="{w}" height="{width*scale}" fill="{colors[i % len(colors)]}" stroke="#202020" stroke-width="2"/>')
        label = zone["name"].replace("&", "&amp;")
        parts.append(f'<text x="{x+w/2}" y="{y0+width*scale/2}" text-anchor="middle" font-family="Arial" font-size="15">{label}</text>')
        parts.append(f'<text x="{x+w/2}" y="{y0+width*scale/2+24}" text-anchor="middle" font-family="Arial" font-size="12">{zone["length_m"]:.2f} m</text>')
    terrace = model["terrace"]
    tx = x0 + model["longitudinal_zones"][-1]["start_m"] * scale + 60
    ty = y0 + width * scale + 25
    tw, th = terrace["width_m"] * scale, terrace["projection_m"] * scale
    parts.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" fill="#f5edcf" stroke="#8a6d20" stroke-width="2" stroke-dasharray="8 5"/>')
    parts.append(f'<text x="{tx+tw/2}" y="{ty+th/2}" text-anchor="middle" font-family="Arial" font-size="14">Partially covered terrace 4.80 m²</text>')
    parts.append('</svg>')
    output.write_text("\n".join(parts), encoding="utf-8")


def make_dxf(model: dict, output: Path) -> None:
    """Write a minimal ASCII DXF containing zone rectangles and labels in mm."""
    lines = ["0", "SECTION", "2", "ENTITIES"]
    width = model["planning_envelope_m"]["modeled_clear_width"] * 1000
    for zone in model["longitudinal_zones"]:
        x1 = zone["start_m"] * 1000
        x2 = (zone["start_m"] + zone["length_m"]) * 1000
        y1, y2 = 0, width
        for a, b, c, d in [(x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)]:
            lines += ["0","LINE","8","ZONES","10",str(a),"20",str(b),"30","0","11",str(c),"21",str(d),"31","0"]
        lines += ["0","TEXT","8","LABELS","10",str((x1+x2)/2),"20",str(width/2),"30","0","40","180","1",zone["name"]]
    lines += ["0","ENDSEC","0","EOF"]
    output.write_text("\n".join(lines) + "\n", encoding="ascii")


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    model = load_model(root / "projects/45hc-single-occupant/design-decisions.json")
    out = root / "outputs/45hc-single-occupant"
    out.mkdir(parents=True, exist_ok=True)
    make_svg(model, out / "45hc-zoning.svg")
    make_dxf(model, out / "45hc-zoning.dxf")


if __name__ == "__main__":
    main()
