#!/usr/bin/env python3
"""Render simple 2D drawing plans from JSON to SVG and PDF."""

import argparse
import json
import math
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape


PAGE_WIDTH = 841.89
PAGE_HEIGHT = 595.28
PAGE_MARGIN = 36
TITLE_HEIGHT = 28
PDF_CIRCLE_K = 0.5522847498
COLOR_PATTERN = re.compile(r"^#[0-9a-fA-F]{6}$")


def number(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number")
    if not math.isfinite(value):
        raise ValueError(f"{field} must be finite")
    return float(value)


def validate_plan(plan, source):
    if not isinstance(plan, dict):
        raise ValueError(f"{source}: the plan must be a JSON object")

    title = plan.get("title")
    units = plan.get("units")
    if not isinstance(title, str) or not title.strip():
        raise ValueError(f"{source}: 'title' must be a non-empty string")
    if not isinstance(units, str) or not units.strip():
        raise ValueError(f"{source}: 'units' must be a non-empty string")

    canvas = plan.get("canvas")
    if not isinstance(canvas, dict):
        raise ValueError(f"{source}: 'canvas' must be an object")
    width = number(canvas.get("width"), "canvas.width")
    height = number(canvas.get("height"), "canvas.height")
    if width <= 0 or height <= 0:
        raise ValueError(f"{source}: canvas width and height must be positive")

    entities = plan.get("entities")
    if not isinstance(entities, list) or not entities:
        raise ValueError(f"{source}: 'entities' must be a non-empty array")

    fields = {
        "line": ("x1", "y1", "x2", "y2"),
        "rect": ("x", "y", "width", "height"),
        "circle": ("cx", "cy", "r"),
        "text": ("x", "y", "size"),
    }
    for index, entity in enumerate(entities):
        prefix = f"{source}: entities[{index}]"
        if not isinstance(entity, dict) or entity.get("type") not in fields:
            raise ValueError(f"{prefix} has an unsupported or missing type")
        for field in fields[entity["type"]]:
            value = number(entity.get(field), f"{prefix}.{field}")
            if field in ("width", "height", "r", "size") and value <= 0:
                raise ValueError(f"{prefix}.{field} must be positive")
        if entity["type"] == "text" and not isinstance(entity.get("text"), str):
            raise ValueError(f"{prefix}.text must be a string")
        for field in ("stroke", "fill"):
            color = entity.get(field)
            if color is not None and color != "none" and (
                not isinstance(color, str) or not COLOR_PATTERN.fullmatch(color)
            ):
                raise ValueError(f"{prefix}.{field} must be #RRGGBB or 'none'")
        if "stroke_width" in entity:
            if number(entity["stroke_width"], f"{prefix}.stroke_width") <= 0:
                raise ValueError(f"{prefix}.stroke_width must be positive")

    return width, height


def color_rgb(color):
    color = color or "#111111"
    return tuple(int(color[index : index + 2], 16) / 255 for index in (1, 3, 5))


def svg_color(color):
    return color if color is not None else "#111111"


def render_svg(plan, width, height):
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" '
        f'role="img" aria-label="{escape(plan["title"], {chr(34): "&quot;"})}">',
        f"<title>{escape(plan['title'])}</title>",
        '<g stroke-linecap="round" stroke-linejoin="round">',
    ]
    for entity in plan["entities"]:
        kind = entity["type"]
        stroke = svg_color(entity.get("stroke"))
        fill = entity.get("fill", "none")
        stroke_width = float(entity.get("stroke_width", 0.5))
        if kind == "line":
            lines.append(
                f'<line x1="{entity["x1"]:g}" y1="{height - entity["y1"]:g}" '
                f'x2="{entity["x2"]:g}" y2="{height - entity["y2"]:g}" '
                f'stroke="{stroke}" stroke-width="{stroke_width:g}"/>'
            )
        elif kind == "rect":
            lines.append(
                f'<rect x="{entity["x"]:g}" y="{height - entity["y"] - entity["height"]:g}" '
                f'width="{entity["width"]:g}" height="{entity["height"]:g}" '
                f'stroke="{stroke}" fill="{fill}" stroke-width="{stroke_width:g}"/>'
            )
        elif kind == "circle":
            lines.append(
                f'<circle cx="{entity["cx"]:g}" cy="{height - entity["cy"]:g}" '
                f'r="{entity["r"]:g}" stroke="{stroke}" fill="{fill}" '
                f'stroke-width="{stroke_width:g}"/>'
            )
        else:
            text_color = svg_color(entity.get("fill", entity.get("stroke")))
            lines.append(
                f'<text x="{entity["x"]:g}" y="{height - entity["y"]:g}" '
                f'font-family="sans-serif" font-size="{entity["size"]:g}" '
                f'fill="{text_color}">{escape(entity["text"])}</text>'
            )
    lines.extend(["</g>", "</svg>"])
    return "\n".join(lines) + "\n"


def pdf_literal(text):
    encoded = text.encode("cp1252", errors="replace")
    return b"(" + encoded.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)") + b")"


def pdf_color(color, operator):
    red, green, blue = color_rgb(color)
    return f"{red:.4f} {green:.4f} {blue:.4f} {operator}\n"


def render_pdf(plan, width, height):
    available_width = PAGE_WIDTH - 2 * PAGE_MARGIN
    available_height = PAGE_HEIGHT - 2 * PAGE_MARGIN - TITLE_HEIGHT
    scale = min(available_width / width, available_height / height)
    offset_x = (PAGE_WIDTH - width * scale) / 2
    offset_y = PAGE_MARGIN + (available_height - height * scale) / 2

    content = [
        "q\n",
        f"{scale:.6f} 0 0 {scale:.6f} {offset_x:.4f} {offset_y:.4f} cm\n",
        "1 J 1 j\n",
    ]
    for entity in plan["entities"]:
        kind = entity["type"]
        stroke = entity.get("stroke", "#111111")
        fill = entity.get("fill", "none")
        stroke_width = float(entity.get("stroke_width", 0.5))
        if stroke != "none":
            content.append(pdf_color(stroke, "RG"))
            content.append(f"{stroke_width:g} w\n")
        if fill != "none":
            content.append(pdf_color(fill, "rg"))
        if kind == "line":
            content.append(
                f'{entity["x1"]:g} {entity["y1"]:g} m '
                f'{entity["x2"]:g} {entity["y2"]:g} l {"S" if stroke != "none" else "n"}\n'
            )
        elif kind == "rect":
            content.append(
                f'{entity["x"]:g} {entity["y"]:g} {entity["width"]:g} {entity["height"]:g} re\n'
            )
            content.append(("B" if stroke != "none" else "f") if fill != "none" else ("S" if stroke != "none" else "n"))
            content.append("\n")
        elif kind == "circle":
            x = float(entity["cx"])
            y = float(entity["cy"])
            radius = float(entity["r"])
            curve = radius * PDF_CIRCLE_K
            content.append(
                f"{x + radius:g} {y:g} m "
                f"{x + radius:g} {y + curve:g} {x + curve:g} {y + radius:g} {x:g} {y + radius:g} c "
                f"{x - curve:g} {y + radius:g} {x - radius:g} {y + curve:g} {x - radius:g} {y:g} c "
                f"{x - radius:g} {y - curve:g} {x - curve:g} {y - radius:g} {x:g} {y - radius:g} c "
                f"{x + curve:g} {y - radius:g} {x + radius:g} {y - curve:g} {x + radius:g} {y:g} c\n"
            )
            content.append(("B" if stroke != "none" else "f") if fill != "none" else ("S" if stroke != "none" else "n"))
            content.append("\n")
        else:
            text_color = entity.get("fill", entity.get("stroke", "#111111"))
            content.append(pdf_color(text_color, "rg"))
            content.append(
                f'BT /F1 {entity["size"]:g} Tf {entity["x"]:g} {entity["y"]:g} Td '
            )
            content.append(pdf_literal(entity["text"]).decode("latin-1"))
            content.append(" Tj ET\n")
    content.extend(["Q\n", "BT /F1 14 Tf 36 559 Td ", pdf_literal(plan["title"]).decode("latin-1"), " Tj ET\n"])
    stream = "".join(content).encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_WIDTH:.2f} {PAGE_HEIGHT:.2f}] "
            "/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
        ).encode("ascii"),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"endstream",
    ]
    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode("ascii"))
        output.extend(obj)
        output.extend(b"\nendobj\n")
    xref_offset = len(output)
    output.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    return bytes(output)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path("plans"))
    parser.add_argument("--output-dir", type=Path, default=Path("generated"))
    args = parser.parse_args(argv)

    sources = sorted(args.input_dir.rglob("*.json"))
    if not sources:
        parser.error(f"no JSON plans found in {args.input_dir}")

    for source in sources:
        try:
            plan = json.loads(source.read_text(encoding="utf-8"))
            width, height = validate_plan(plan, source)
        except (OSError, json.JSONDecodeError, ValueError) as error:
            print(error, file=sys.stderr)
            return 1

        relative = source.relative_to(args.input_dir).with_suffix("")
        destination = args.output_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        (destination.with_suffix(".svg")).write_text(
            render_svg(plan, width, height), encoding="utf-8"
        )
        (destination.with_suffix(".pdf")).write_bytes(render_pdf(plan, width, height))
        print(f"Rendered {source} -> {destination}.svg and {destination}.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
