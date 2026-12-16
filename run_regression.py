
"""
AI-CAD Assistant - FreeCAD Regression Test Suite

Runs engineering validation, planning, sketch, constraint,
adapter and complete text-to-CAD regression tests.

Designed to run inside FreeCAD Python.
"""

from pathlib import Path
from types import SimpleNamespace
import os
import sys

import FreeCAD as App
import Part


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

def find_project_root():
    candidates = []

    configured_root = os.environ.get("AI_CAD_ASSISTANT_ROOT")

    if configured_root:
        candidates.append(Path(configured_root))

    script_file = globals().get("__file__")

    if script_file:
        candidates.append(Path(script_file).resolve().parent)

    current = Path.cwd()
    candidates.extend([current, *current.parents])

    for candidate in candidates:
        if (candidate / "src" / "ai_cad_assistant").is_dir():
            return candidate.resolve()

    raise RuntimeError(
        "Could not locate AI-CAD Assistant project."
    )


PROJECT_ROOT = find_project_root()
SOURCE_DIR = PROJECT_ROOT / "src"

if str(SOURCE_DIR) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIR))


# --------------------------------------------------
# 2. PROJECT IMPORTS
# --------------------------------------------------

from ai_cad_assistant.core.design_spec import BoxSpec
from ai_cad_assistant.core.design_planner import plan_from_prompt

from ai_cad_assistant.cad_adapters.constraint_manager import (
    add_geometric_constraint
)

from ai_cad_assistant.cad_adapters.freecad.sketch_builder import (
    create_rectangle_sketch
)

from ai_cad_assistant.cad_adapters.freecad.freecad_adapter import (
    create_box,
    create_box_from_prompt
)


print("\nProject root:", PROJECT_ROOT)


# --------------------------------------------------
# 3. TEST EXECUTION AND DOCUMENT CLEANUP
# --------------------------------------------------

results = []


def run_test(name, test_function):
    """
    Run one test and close only the FreeCAD documents
    created during that test.
    """

    existing_documents = set(App.listDocuments().keys())

    success = True
    message = "Passed"

    try:
        test_function()

    except Exception as error:
        success = False
        message = f"{type(error).__name__}: {error}"

    finally:
        current_documents = set(App.listDocuments().keys())

        new_documents = current_documents - existing_documents

        for document_name in new_documents:
            try:
                App.closeDocument(document_name)

            except Exception as error:
                success = False
                message = (
                    f"Document cleanup failed for "
                    f"{document_name}: {error}"
                )

    results.append((name, success, message))

    if success:
        print("PASS:", name)
    else:
        print("FAIL:", name, "-", message)


# --------------------------------------------------
# 4. ENGINEERING VALIDATION TESTS
# --------------------------------------------------

def test_valid_box():
    assert BoxSpec(120, 60, 25).validate() is True


def test_zero_dimension():
    try:
        BoxSpec(0, 60, 25).validate()
    except ValueError:
        return

    raise AssertionError("Zero dimension was accepted")


def test_negative_dimension():
    try:
        BoxSpec(-10, 60, 25).validate()
    except ValueError:
        return

    raise AssertionError("Negative dimension was accepted")


def test_nan_dimension():
    try:
        BoxSpec(float("nan"), 60, 25).validate()
    except ValueError:
        return

    raise AssertionError("NaN was accepted")


def test_infinite_dimension():
    try:
        BoxSpec(120, float("inf"), 25).validate()
    except ValueError:
        return

    raise AssertionError("Infinity was accepted")


def test_unsupported_units():
    try:
        BoxSpec(120, 60, 25, "inch").validate()
    except ValueError:
        return

    raise AssertionError("Unsupported units were accepted")


def test_string_dimension():
    try:
        BoxSpec("abc", 60, 25).validate()
    except ValueError:
        return

    raise AssertionError("String dimension was accepted")


def test_none_dimension():
    try:
        BoxSpec(120, None, 25).validate()
    except ValueError:
        return

    raise AssertionError("None dimension was accepted")


def test_boolean_dimension():
    try:
        BoxSpec(120, True, 25).validate()
    except ValueError:
        return

    raise AssertionError("Boolean dimension was accepted")


# --------------------------------------------------
# 5. DESIGN PLANNER TEST
# --------------------------------------------------

def test_design_planner():
    design = plan_from_prompt(
        "Create a box 120 x 60 x 25 mm"
    )

    assert design is not None
    assert design.feature_type == "box"

    assert design.parameters["length"] == 120
    assert design.parameters["width"] == 60
    assert design.parameters["height"] == 25


# --------------------------------------------------
# 6. SKETCH BUILDER TEST
# --------------------------------------------------

def test_sketch_builder():
    doc = App.newDocument("Regression_Sketch_Test")

    sketch = create_rectangle_sketch(
        doc,
        100,
        50,
        label="Regression Rectangle"
    )

    doc.recompute()

    assert len(sketch.Geometry) == 4
    assert sketch.FullyConstrained is True
    assert sketch.Shape.isValid() is True


# --------------------------------------------------
# 7. CONSTRAINT MANAGER TESTS
# --------------------------------------------------

def test_constraint_manager():
    doc = App.newDocument("Regression_Constraint_Test")

    sketch = doc.addObject(
        "Sketcher::SketchObject",
        "TestSketch"
    )

    line1 = Part.LineSegment(
        App.Vector(0, 0, 0),
        App.Vector(40, 0, 0)
    )

    line2 = Part.LineSegment(
        App.Vector(0, 20, 0),
        App.Vector(30, 20, 0)
    )

    sketch.addGeometry(line1, False)
    sketch.addGeometry(line2, False)

    doc.recompute()

    add_geometric_constraint(
        sketch,
        "Parallel",
        0,
        1
    )

    doc.recompute()

    assert sketch.ConstraintCount == 1

    add_geometric_constraint(
        sketch,
        "Distance",
        0,
        60.0
    )

    doc.recompute()

    assert sketch.ConstraintCount == 2

    assert abs(
        sketch.getDatum(1).Value - 60.0
    ) < 0.001


def test_invalid_constraint():
    doc = App.newDocument(
        "Regression_Invalid_Constraint"
    )

    sketch = doc.addObject(
        "Sketcher::SketchObject",
        "TestSketch"
    )

    try:
        add_geometric_constraint(
            sketch,
            "InvalidConstraint",
            0,
            1
        )

    except ValueError:
        return

    raise AssertionError(
        "Invalid constraint was accepted"
    )


# --------------------------------------------------
# 8. FREECAD ADAPTER VALIDATION TEST
# --------------------------------------------------

def test_adapter_invalid_dimensions():
    """
    Verify that the FreeCAD adapter rejects invalid
    dimensions independently of BoxSpec.
    """

    invalid_values = [
        0,
        -10,
        float("nan"),
        float("inf"),
        "abc",
        None,
        True
    ]

    for invalid_value in invalid_values:

        design = SimpleNamespace(
            feature_type="box",
            name="Invalid Test Box",
            parameters={
                "length": invalid_value,
                "width": 60,
                "height": 25
            }
        )

        try:
            create_box(design)

        except ValueError:
            continue

        raise AssertionError(
            f"Adapter accepted invalid length: "
            f"{invalid_value!r}"
        )

    missing_dimension_design = SimpleNamespace(
        feature_type="box",
        name="Missing Dimension Test",
        parameters={
            "length": 120,
            "width": 60
        }
    )

    try:
        create_box(missing_dimension_design)

    except ValueError:
        return

    raise AssertionError(
        "Adapter accepted a missing height dimension"
    )


# --------------------------------------------------
# 9. COMPLETE TEXT-TO-CAD WORKFLOW
# --------------------------------------------------

def test_complete_cad_workflow():
    doc = App.newDocument("Regression_Final_CAD")

    body = create_box_from_prompt(
        "Create a box 120 x 60 x 25 mm",
        document=doc
    )

    shape = body.Tip.Shape
    bbox = shape.BoundBox

    assert abs(shape.Volume - 180000.0) < 0.001

    assert abs(bbox.XLength - 120.0) < 0.001
    assert abs(bbox.YLength - 60.0) < 0.001
    assert abs(bbox.ZLength - 25.0) < 0.001

    assert shape.isValid() is True
    assert len(shape.Solids) == 1


# --------------------------------------------------
# 10. TEST REGISTRY
# --------------------------------------------------

test_cases = [
    ("Valid BoxSpec", test_valid_box),
    ("Zero Dimension Rejection", test_zero_dimension),
    ("Negative Dimension Rejection", test_negative_dimension),
    ("NaN Rejection", test_nan_dimension),
    ("Infinity Rejection", test_infinite_dimension),
    ("Unsupported Units Rejection", test_unsupported_units),
    ("String Dimension Rejection", test_string_dimension),
    ("None Dimension Rejection", test_none_dimension),
    ("Boolean Dimension Rejection", test_boolean_dimension),
    ("Design Planner", test_design_planner),
    ("Sketch Builder", test_sketch_builder),
    ("Constraint Manager", test_constraint_manager),
    ("Invalid Constraint Rejection", test_invalid_constraint),
    ("Adapter Invalid Dimensions", test_adapter_invalid_dimensions),
    ("Complete Text-to-CAD Workflow", test_complete_cad_workflow),
]


# --------------------------------------------------
# 11. RUN COMPLETE REGRESSION SUITE
# --------------------------------------------------

print("\n========== RUNNING REGRESSION TESTS ==========\n")

for name, test_function in test_cases:
    run_test(name, test_function)


# --------------------------------------------------
# 12. FINAL REGRESSION REPORT
# --------------------------------------------------

print("\n========== REGRESSION TEST REPORT ==========")

passed = sum(
    1 for result in results if result[1]
)

failed = len(results) - passed
total = len(results)

REGRESSION_EXIT_CODE = 0 if failed == 0 else 1

print("Total Tests:", total)
print("Passed:", passed)
print("Failed:", failed)

print("\nIndividual Results:")

for name, success, message in results:
    status = "PASS" if success else "FAIL"

    print(
        status,
        "|",
        name,
        "|",
        message
    )

print("\n============================================")

if REGRESSION_EXIT_CODE == 0:
    print("REGRESSION STATUS: ALL TESTS PASSED")
else:
    print("REGRESSION STATUS: FAILED")

print("Regression exit code:", REGRESSION_EXIT_CODE)

print("============================================")


# --------------------------------------------------
# 13. OPTIONAL PROCESS EXIT
# --------------------------------------------------

# Keep this disabled when running inside the FreeCAD GUI.
# Enable it for automated execution when a non-zero
# process exit status is required.

exit_on_failure = os.environ.get(
    "AI_CAD_ASSISTANT_EXIT_ON_FAILURE",
    ""
).strip().lower() in ("1", "true", "yes")

if exit_on_failure and REGRESSION_EXIT_CODE != 0:
    raise SystemExit(REGRESSION_EXIT_CODE)
