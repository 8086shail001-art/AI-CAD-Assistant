
"""
Geometric constraint manager.

Provides reusable tools for applying
geometric relationships to FreeCAD sketches.
"""

import FreeCAD as App
import Sketcher


SUPPORTED_CONSTRAINTS = {
    # Geometric constraints
    "Horizontal",
    "Vertical",
    "Coincident",
    "Parallel",
    "Perpendicular",
    "Equal",
    "Tangent",
    "Symmetric",

    # Dimensional constraints
    "Distance",
}


def add_geometric_constraint(sketch, constraint_type, *args):
    """
    Add a geometric constraint to a sketch.
    """

    if constraint_type not in SUPPORTED_CONSTRAINTS:
        raise ValueError(
            f"Unsupported geometric constraint: {constraint_type}"
        )

    constraint = Sketcher.Constraint(
        constraint_type,
        *args
    )

    constraint_index = sketch.addConstraint(constraint)

    return constraint_index


def validate_sketch(sketch):
    """
    Recompute and validate a sketch.
    """

    sketch.Document.recompute()

    if not sketch.Shape.isValid():
        raise RuntimeError("Sketch geometry is invalid.")

    if not sketch.FullyConstrained:
        raise RuntimeError("Sketch is not fully constrained.")

    return True
