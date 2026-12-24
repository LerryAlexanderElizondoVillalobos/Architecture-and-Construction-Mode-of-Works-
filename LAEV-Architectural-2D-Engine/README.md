# LAEV Architectural 2D Engine

This module uses [ArchLang](https://github.com/ChanMeng666/archlang), an MIT-licensed floor-plan DSL/compiler, as its first export backend.

## First example: 45 HC apartment

Source: `examples/apartamento-45hc/plan.arch`

The GitHub Actions workflow validates the source and exports:

- SVG — vector preview
- PDF — printable drawing
- PNG — quick visual preview
- DXF — editable CAD exchange file

Run the workflow manually from **Actions → LAEV Architectural 2D Engine → Run workflow**, or update a `.arch` file under this module.

## Geometry assumptions

The example uses a preliminary interior envelope of 13,300 × 2,150 mm, with longitudinal zones of 2,200, 5,000, 2,300 and 3,800 mm. The adjoining terrace is represented as a 2,400 × 2,000 mm zone.

These are conceptual dimensions, not verified container specifications or construction dimensions. Confirm the actual container, insulation, structural openings, doors, windows, clearances, plumbing, electrical and local code requirements before construction.

ArchLang is a plan compiler, not a permit-ready BIM or structural design system. See its upstream limitations and documentation before relying on its output.
