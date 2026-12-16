
"""
CAD-independent design planner.
"""

from dataclasses import dataclass

from ai_cad_assistant.core.design_spec import BoxSpec
from ai_cad_assistant.core.prompt_parser import parse_box_prompt


@dataclass
class PlannedDesign:
    name: str
    feature_type: str
    parameters: dict
    units: str


def plan_box(spec: BoxSpec) -> PlannedDesign:
    """Convert a box specification into a design plan."""

    spec.validate()

    return PlannedDesign(
        name="Rectangular Block",
        feature_type="box",
        parameters={
            "length": spec.length,
            "width": spec.width,
            "height": spec.height,
        },
        units=spec.units,
    )


def plan_from_prompt(prompt: str) -> PlannedDesign:
    """Convert a natural-language prompt into a design plan."""

    spec = parse_box_prompt(prompt)

    return plan_box(spec)
