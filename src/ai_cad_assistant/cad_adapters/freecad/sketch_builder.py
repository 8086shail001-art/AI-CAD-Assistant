
"""
FreeCAD sketch builder.

Creates fully constrained rectangular sketches.
"""

import math
import FreeCAD as App
import Sketcher
import Part


def _validate_dimension(value, name):
    """Validate an individual sketch dimension."""

    if isinstance(value, bool):
        raise ValueError(
            f"{name} must be a numeric dimension."
        )

    try:
        value = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            f"{name} must be a valid numeric dimension."
        ) from None

    if not math.isfinite(value) or value <= 0:
        raise ValueError(
            f"{name} must be finite and positive."
        )

    return value


def create_rectangle_sketch(
    document,
    length,
    width,
    label="Base Rectangle Sketch"
):
    """Create and validate a fully constrained rectangle."""

    length = _validate_dimension(length, "Length")
    width = _validate_dimension(width, "Width")

    sketch = document.addObject(
        "Sketcher::SketchObject",
        "BaseSketch"
    )

    sketch.Label = label

    points = [
        App.Vector(0, 0, 0),
        App.Vector(length, 0, 0),
        App.Vector(length, width, 0),
        App.Vector(0, width, 0)
    ]

    for i in range(4):
        sketch.addGeometry(
            Part.LineSegment(
                points[i],
                points[(i + 1) % 4]
            ),
            False
        )

    # Connect rectangle edges.
    for i in range(4):
        sketch.addConstraint(
            Sketcher.Constraint(
                "Coincident", i, 2, (i + 1) % 4, 1
            )
        )

    # Horizontal and vertical relationships.
    sketch.addConstraint(
        Sketcher.Constraint("Horizontal", 0)
    )
    sketch.addConstraint(
        Sketcher.Constraint("Vertical", 1)
    )
    sketch.addConstraint(
        Sketcher.Constraint("Horizontal", 2)
    )
    sketch.addConstraint(
        Sketcher.Constraint("Vertical", 3)
    )

    # Dimensional constraints.
    sketch.addConstraint(
        Sketcher.Constraint("Distance", 0, length)
    )
    sketch.addConstraint(
        Sketcher.Constraint("Distance", 1, width)
    )

    # Anchor first vertex to the origin.
    sketch.addConstraint(
        Sketcher.Constraint("Coincident", 0, 1, -1, 1)
    )

    document.recompute()

    if not sketch.Shape.isValid():
        raise RuntimeError("Sketch geometry is invalid.")

    if not sketch.FullyConstrained:
        raise RuntimeError("Sketch is not fully constrained.")

    return sketch
