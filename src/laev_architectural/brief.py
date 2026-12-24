"""Structural validation for architectural briefs; no inferred facts or geometry."""
from typing import Any

REQUIRED_TOP_LEVEL = {"schema_version", "project", "building", "spaces", "constraints"}


def validate_brief(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED_TOP_LEVEL - data.keys()
    if missing:
        errors.append("Missing top-level fields: " + ", ".join(sorted(missing)))
    if data.get("schema_version") != "0.1.0":
        errors.append("schema_version must be '0.1.0'")
    project = data.get("project")
    if not isinstance(project, dict) or not isinstance(project.get("name"), str) or not project.get("name", "").strip():
        errors.append("project.name must be a non-empty string")
    building = data.get("building")
    if not isinstance(building, dict):
        errors.append("building must be an object")
    elif building.get("levels") is not None and (not isinstance(building["levels"], int) or building["levels"] < 1):
        errors.append("building.levels must be a positive integer or null")
    spaces = data.get("spaces")
    if not isinstance(spaces, list):
        errors.append("spaces must be an array")
    else:
        for index, space in enumerate(spaces):
            if not isinstance(space, dict):
                errors.append(f"spaces[{index}] must be an object")
                continue
            if not isinstance(space.get("name"), str) or not space.get("name", "").strip():
                errors.append(f"spaces[{index}].name must be a non-empty string")
            quantity = space.get("quantity", 1)
            if not isinstance(quantity, int) or quantity < 1:
                errors.append(f"spaces[{index}].quantity must be a positive integer")
    if not isinstance(data.get("constraints"), list):
        errors.append("constraints must be an array")
    return errors
