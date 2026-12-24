import json
import tempfile
import unittest
from pathlib import Path

from tools.render_plans import render_pdf, render_svg, validate_plan


class RenderPlansTests(unittest.TestCase):
    def setUp(self):
        self.plan = {
            "title": "Plano de prueba",
            "units": "m",
            "canvas": {"width": 10, "height": 8},
            "entities": [
                {"type": "line", "x1": 0, "y1": 0, "x2": 10, "y2": 8},
                {"type": "rect", "x": 1, "y": 1, "width": 3, "height": 2},
                {"type": "circle", "cx": 6, "cy": 4, "r": 1},
                {"type": "text", "x": 2, "y": 3, "size": 0.3, "text": "Sala (A)"},
            ],
        }

    def test_renders_svg_and_valid_pdf(self):
        width, height = validate_plan(self.plan, "test.json")

        svg = render_svg(self.plan, width, height)
        pdf = render_pdf(self.plan, width, height)

        self.assertIn("<svg", svg)
        self.assertIn("Sala (A)", svg)
        self.assertTrue(pdf.startswith(b"%PDF-1.4"))
        self.assertIn(b"xref\n", pdf)
        self.assertTrue(pdf.endswith(b"%%EOF\n"))

    def test_rejects_non_positive_canvas_size(self):
        invalid = dict(self.plan, canvas={"width": 0, "height": 8})
        with self.assertRaisesRegex(ValueError, "must be positive"):
            validate_plan(invalid, "test.json")

    def test_rejects_unknown_entity(self):
        invalid = dict(self.plan, entities=[{"type": "door"}])
        with self.assertRaisesRegex(ValueError, "unsupported"):
            validate_plan(invalid, "test.json")

    def test_example_plan_is_valid_json(self):
        source = Path("plans/example-floor-plan.json")
        plan = json.loads(source.read_text(encoding="utf-8"))
        validate_plan(plan, source)


if __name__ == "__main__":
    unittest.main()
