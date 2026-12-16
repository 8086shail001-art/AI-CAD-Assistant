
"""
FreeCAD adapter.

Converts CAD-independent design plans
into editable, parametric FreeCAD models.
"""

import math
import FreeCAD as App

from ai_cad_assistant.cad_adapters.freecad.sketch_builder import (
    create_rectangle_sketch
)


def create_box(design, document=None):
    """Create a parametric sketch-based rectangular block."""

    if design.feature_type != "box":
        raise ValueError("Unsupported feature type.")

    params = design.parameters

    raw_dimensions = []

    try:
        raw_dimensions = [
            params["length"],
            params["width"],
            params["height"]
        ]

        # Reject Boolean values before float conversion.
        if any(isinstance(value, bool) for value in raw_dimensions):
            raise ValueError(
                "Boolean values are not valid box dimensions."
            )

        length, width, height = map(float, raw_dimensions)

    except (KeyError, TypeError, ValueError, OverflowError):
        raise ValueError(
            "Box dimensions must be valid numbers."
        ) from None

    if any(
        not math.isfinite(value) or value <= 0
        for value in (length, width, height)
    ):
        raise ValueError(
            "All dimensions must be finite and positive."
        )

    if document is None:
        document = App.newDocument("AICAD_Model")

    body = document.addObject("PartDesign::Body", "MainBody")
    body.Label = design.name

    sketch = create_rectangle_sketch(
        document,
        length,
        width,
        label=f"Base Profile - {length} x {width} mm"
    )

    body.addObject(sketch)
    document.recompute()

    pad = body.newObject("PartDesign::Pad", "BasePad")
    pad.Label = f"Pad - {height} mm"
    pad.Profile = sketch
    pad.Length = height

    document.recompute()

    sketch.Visibility = False

    if pad.Shape.isNull() or not pad.Shape.isValid():
        raise RuntimeError("Generated geometry is invalid.")

    if len(pad.Shape.Solids) != 1:
        raise RuntimeError("Expected exactly one solid.")

    return body


def create_box_from_prompt(prompt, document=None):
    """Convert a prompt into a FreeCAD rectangular model."""

    from ai_cad_assistant.core.design_planner import plan_from_prompt

    design = plan_from_prompt(prompt)

    return create_box(design, document=document)
