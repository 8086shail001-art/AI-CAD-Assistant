
"""
FreeCAD adapter.

Converts CAD-independent design plans
into editable, parametric FreeCAD models.
"""

import FreeCAD as App
import Sketcher
import Part


def create_box(design, document=None):
    """Create a fully constrained sketch-based rectangular block."""

    if design.feature_type != "box":
        raise ValueError("Unsupported feature type.")

    params = design.parameters

    length = params["length"]
    width = params["width"]
    height = params["height"]

    if any(value <= 0 for value in (length, width, height)):
        raise ValueError("All dimensions must be positive.")

    if document is None:
        document = App.newDocument("AICAD_Model")

    # Create Part Design Body.
    body = document.addObject("PartDesign::Body", "MainBody")
    body.Label = design.name

    # Create rectangular sketch.
    sketch = document.addObject(
        "Sketcher::SketchObject",
        "BaseSketch"
    )
    body.addObject(sketch)
    sketch.Label = f"Base Profile - {length} x {width} mm"

    points = [
        App.Vector(0, 0, 0),
        App.Vector(length, 0, 0),
        App.Vector(length, width, 0),
        App.Vector(0, width, 0)
    ]

    for i in range(4):
        sketch.addGeometry(
            Part.LineSegment(points[i], points[(i + 1) % 4]),
            False
        )

    # Connect rectangle edges.
    for i in range(4):
        sketch.addConstraint(
            Sketcher.Constraint(
                "Coincident", i, 2, (i + 1) % 4, 1
            )
        )

    # Apply horizontal and vertical constraints.
    sketch.addConstraint(Sketcher.Constraint("Horizontal", 0))
    sketch.addConstraint(Sketcher.Constraint("Vertical", 1))
    sketch.addConstraint(Sketcher.Constraint("Horizontal", 2))
    sketch.addConstraint(Sketcher.Constraint("Vertical", 3))

    # Apply dimensions.
    sketch.addConstraint(Sketcher.Constraint("Distance", 0, length))
    sketch.addConstraint(Sketcher.Constraint("Distance", 1, width))

    # Anchor sketch at origin.
    sketch.addConstraint(
        Sketcher.Constraint("Coincident", 0, 1, -1, 1)
    )

    document.recompute()

    if not sketch.FullyConstrained:
        raise RuntimeError("Sketch is not fully constrained.")

    # Create Pad.
    pad = body.newObject("PartDesign::Pad", "BasePad")
    pad.Label = f"Pad - {height} mm"
    pad.Profile = sketch
    pad.Length = height

    document.recompute()

    sketch.Visibility = False

    # Validate final geometry.
    if not pad.Shape.isValid():
        raise RuntimeError("Generated geometry is invalid.")

    if len(pad.Shape.Solids) != 1:
        raise RuntimeError("Expected exactly one solid.")

    return body
def create_box_from_prompt(prompt, document=None):
    """
    Convert a user prompt into a design plan
    and generate the FreeCAD model.
    """

    from core.design_planner import plan_from_prompt

    design = plan_from_prompt(prompt)

    body = create_box(
        design,
        document=document
    )

    return body