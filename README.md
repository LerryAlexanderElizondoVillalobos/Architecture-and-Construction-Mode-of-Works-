# LAEV Architectural 2D Engine

A language-driven architectural planning engine developed inside the Architecture and Construction Mode of Works repository.

## Objective
Transform an architectural description into a structured brief, validate requirements, generate a spatial proposal, and export consistent SVG/DXF/PDF drawings.

**Core principle:** the language model interprets intent; deterministic software owns geometry, constraints, measurements, and validation.

## Development
Development and automated validation run through GitHub Actions. No local development environment is required for the standard CI workflow.

Milestones: (1) versioned architectural brief schema, (2) structured validation, (3) spatial planning, (4) deterministic geometry and SVG/DXF exporters, (5) optional interchangeable language-model adapter, (6) downloadable workflow artifacts.

## Layout
- `.github/workflows/`: automated workflows.
- `schemas/`: versioned JSON contracts.
- `src/laev_architectural/`: engine implementation.
- `tests/`: automated tests.
- `examples/`: sample briefs.

Run from GitHub → Actions → **LAEV Architectural Engine CI** → Run workflow.

The bootstrap validates the schema and Python package. It does not yet claim to generate architectural plans; that capability comes in later milestones.

API credentials belong in GitHub Actions secrets, never in source code.
