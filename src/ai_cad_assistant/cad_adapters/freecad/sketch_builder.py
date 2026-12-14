"""
FreeCAD sketch builder.

Creates a rectangular sketch with dimensional constraints.
"""

import FreeCAD as App
import Sketcher
import Part

def create_rectangle_sketch(document, length, width):
    """Create a fully constrained rectangular sketch."""

    if length <= 0 or width <= 0:
        raise ValueError("Length and width must be positive.")

    sketch = document.addObject(
        "Sketcher::SketchObject",
        "BaseSketch"
    )

    sketch.Label = "Base Rectangle Sketch"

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

    # Connect the four lines.
    for i in range(4):
        sketch.addConstraint(
            Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1)
        )

    # Make opposite sides horizontal and vertical.
    sketch.addConstraint(Sketcher.Constraint("Horizontal", 0))
    sketch.addConstraint(Sketcher.Constraint("Vertical", 1))
    sketch.addConstraint(Sketcher.Constraint("Horizontal", 2))
    sketch.addConstraint(Sketcher.Constraint("Vertical", 3))

    # Set rectangle dimensions.
    sketch.addConstraint(Sketcher.Constraint("Distance", 0, length))
    sketch.addConstraint(Sketcher.Constraint("Distance", 1, width))

    # Anchor the rectangle at the origin.
    sketch.addConstraint(Sketcher.Constraint("Coincident", 0, 1, -1, 1))

    document.recompute()

    # Validate sketch geometry.
    if not sketch.Shape.isValid():
        raise RuntimeError("Sketch geometry is invalid.")

    # Verify that all sketch degrees of freedom are constrained.
    if not sketch.FullyConstrained:
        raise RuntimeError("Sketch is not fully constrained.")

    return sketch
    