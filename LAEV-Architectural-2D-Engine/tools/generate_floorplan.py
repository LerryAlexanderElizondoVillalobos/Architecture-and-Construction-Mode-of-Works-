#!/usr/bin/env python3
"""Generate a simple, dependency-light 2D concept plan for the LAEV 45HC apartment. SVG is the guaranteed baseline output."""
from pathlib import Path
import math

ROOT = Path("dist/apartamento-45hc")
ROOT.mkdir(parents=True, exist_ok=True)

# Conceptual clear envelope only; dimensions must be field-verified.
SCALE = 60  # SVG pixels per metre
OX, OY = 100, 130
W, H = 13.30, 2.15
TERRACE = (3.50, 2.15, 2.40, 2.00)

def px(x): return OX + x * SCALE
def py(y): return OY + y * SCALE

def rect(x, y, w, h, cls="", rx=0):
    return f'<rect x="{px(x):.1f}" y="{py(y):.1f}" width="{w*SCALE:.1f}" height="{h*SCALE:.1f}" class="{cls}" rx="{rx}"/>'

def line(x1, y1, x2, y2, cls="wall"):
    return f'<line x1="{px(x1):.1f}" y1="{py(y1):.1f}" x2="{px(x2):.1f}" y2="{py(y2):.1f}" class="{cls}"/>'

def text(x, y, value, size=13, cls="label", anchor="middle"):
    return f'<text x="{px(x):.1f}" y="{py(y):.1f}" font-size="{size}" class="{cls}" text-anchor="{anchor}">{value}</text>'

parts = [
'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="560" viewBox="0 0 1100 560">',
'<title>LAEV — Apartamento en contenedor 45 HC</title>',
'<desc>Plano conceptual esquemático. Dimensiones interiores provisionales: 13.30 por 2.15 metros. No apto para construcción sin verificación.</desc>',
'''<style>
text{font-family:Arial,sans-serif;fill:#20252b}.title{font-size:23px;font-weight:700}.subtitle{font-size:12px;fill:#555}
.room{fill:#f7f7f4;stroke:#252a30;stroke-width:5}.partition{stroke:#252a30;stroke-width:4}
.furniture{fill:#dce7ee;stroke:#526675;stroke-width:1.8}.fixture{fill:#e8e2d8;stroke:#6d6256;stroke-width:1.5}
.terrace{fill:#edf3e8;stroke:#71866b;stroke-width:2;stroke-dasharray:7 5}
.label{font-size:13px;font-weight:600}.small{font-size:10px;fill:#59616a}.dim{font-size:11px;fill:#46515c}
.door{stroke:#8a5b37;stroke-width:2;fill:none}.window{stroke:#4286a8;stroke-width:6}
</style>''',
'<rect width="1100" height="560" fill="#fff"/>',
'<text x="70" y="42" class="title">LAEV — APARTAMENTO 45 HC</text>',
'<text x="70" y="65" class="subtitle">Planta esquemática · una planta · 1 ocupante · cotas en metros</text>',
]
# Terrace behind the long social-room facade
parts += [rect(*TERRACE, "terrace"), text(4.70, 3.05, "TERRAZA INTEGRADA", 13), text(4.70, 3.35, "2.40 × 2.00 m · 4.80 m²", 10, "small")]
# Main envelope
parts += [rect(0, 0, W, H, "room")]
# Internal partitions
for x in (2.20, 7.20, 9.50):
    parts.append(line(x, 0, x, H, "partition"))
# Room labels
parts += [
 text(1.10, 0.72, "ACCESO", 13), text(1.10, 1.02, "2.20 m", 10, "small"),
 text(4.70, 0.55, "SALA · COCINA · COMEDOR", 13), text(4.70, 0.83, "5.00 m", 10, "small"),
 text(8.35, 0.62, "BAÑO", 13), text(8.35, 0.90, "2.30 m", 10, "small"),
 text(11.40, 0.62, "DORMITORIO", 13), text(11.40, 0.90, "3.80 m", 10, "small"),
]
# Bedroom double bed, bathroom fixtures, kitchen line, fridge
parts += [
 rect(10.30, 0.30, 1.40, 1.55, "furniture", 5),
 text(11.00, 1.12, "CAMA", 10, "small"), text(11.00, 1.34, "1.40 × 1.90", 9, "small"),
 rect(7.35, 0.15, 0.90, 0.75, "fixture", 4), text(7.80, 0.58, "DUCHA", 9, "small"),
 rect(8.55, 1.35, 0.40, 0.55, "fixture", 4), text(8.75, 1.68, "WC", 9, "small"),
 rect(8.95, 0.20, 0.45, 0.40, "fixture", 4), text(9.18, 0.46, "LAV", 8, "small"),
 rect(2.55, 0.15, 3.20, 0.42, "furniture", 3), text(4.15, 0.42, "MOBILIARIO DE COCINA", 9, "small"),
 rect(6.15, 0.15, 0.70, 0.70, "furniture", 3), text(6.50, 0.55, "REFRI", 8, "small"),
]
# Door openings are shown as simplified gaps/arcs, not construction details.
for x in (2.20, 7.20, 9.50):
    parts.append(line(x, 0.85, x, 1.55, "door"))
# Terrace sliding opening at upper edge of social zone
parts += [line(3.90, 0, 5.50, 0, "window"), text(4.70, -0.22, "CORREDERA A TERRAZA", 9, "small")]
# Windows on lower edge
parts += [line(3.80, H, 5.60, H, "window"), line(10.80, H, 12.00, H, "window")]
# Dimensions and note
parts += [
 line(0, -0.55, W, -0.55, "dim"),
 text(W/2, -0.68, "13.30 m · ENVOLVENTE INTERIOR PROVISIONAL", 11, "dim"),
 text(W/2, 2.55, "ANCHO INTERIOR PROVISIONAL: 2.15 m", 10, "dim"),
 '<text x="70" y="440" class="subtitle">NOTA: esquema conceptual; verificar dimensiones reales, estructura, aislamiento, ventilación, instalaciones y normativa antes de construir.</text>',
 '<text x="70" y="462" class="subtitle">La terraza se representa como superficie exterior adosada; confirmar su solución estructural y de cubierta.</text>',
 '<text x="70" y="510" class="subtitle">LAEV Architectural 2D Engine · salida de visualización básica</text>',
 '</svg>'
]
svg = "\n".join(parts)
(ROOT / "apartamento-45hc.svg").write_text(svg, encoding="utf-8")

# DXF R12: envelope, partitions, terrace and furniture as basic linework.
dxf = ["0","SECTION","2","ENTITIES"]
def dxf_line(x1,y1,x2,y2,layer="WALL"):
    dxf.extend(["0","LINE","8",layer,"10",str(x1*1000),"20",str(y1*1000),"30","0","11",str(x2*1000),"21",str(y2*1000),"31","0"])
for a,b,c,d in [(0,0,W,0),(W,0,W,H),(W,H,0,H),(0,H,0,0),(2.2,0,2.2,H),(7.2,0,7.2,H),(9.5,0,9.5,H),(3.5,2.15,5.9,2.15),(5.9,2.15,5.9,4.15),(5.9,4.15,3.5,4.15),(3.5,4.15,3.5,2.15)]:
    dxf_line(a,b,c,d)
dxf.extend(["0","ENDSEC","0","EOF"])
(ROOT / "apartamento-45hc.dxf").write_text("\n".join(dxf)+"\n", encoding="utf-8")

# PDF and PNG are secondary exports; SVG remains the guaranteed visual source.
try:
    import cairosvg
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(ROOT / "apartamento-45hc.png"), output_width=1650)
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=str(ROOT / "apartamento-45hc.pdf"))
except Exception as exc:
    print(f"Optional raster/PDF conversion unavailable: {exc}")
    print("SVG and DXF were generated successfully.")

print("Generated:", ", ".join(p.name for p in sorted(ROOT.iterdir())))
