
# AI-CAD Assistant

**A rule-based natural-language-to-parametric-CAD prototype built with Python and FreeCAD.**

AI-CAD Assistant explores a structured workflow for converting simple engineering descriptions into editable 3D CAD geometry.

The current prototype accepts rectangular-block dimensions in natural language, validates engineering parameters, generates a CAD-independent design plan, and builds a fully constrained sketch-based parametric model in FreeCAD.

## Project Status

- Version: 0.1.0
- Status: Working prototype
- CAD platform: FreeCAD 1.1
- Programming language: Python
- Regression tests: 15 passed, 0 failed

## Features

- Parses supported natural-language descriptions of rectangular blocks.
- Extracts length, width, and height in millimetres.
- Validates positive, finite numeric dimensions.
- Rejects invalid values, including Boolean, missing, non-numeric, NaN, and infinite dimensions.
- Separates CAD-independent design planning from CAD-specific implementation.
- Generates an editable FreeCAD PartDesign Body.
- Creates a rectangular sketch with geometric and dimensional constraints.
- Anchors the sketch to the origin and verifies that it is fully constrained.
- Generates a parametric Pad feature.
- Validates the resulting geometry and checks that it contains exactly one solid.

## Architecture

The project follows a modular architecture:

```text
AI-CAD-Assistant/
|-- src/
|   `-- ai_cad_assistant/
|       |-- __init__.py
|       |-- config.py
|       |-- core/
|       |   |-- __init__.py
|       |   |-- design_spec.py
|       |   |-- prompt_parser.py
|       |   `-- design_planner.py
|       `-- cad_adapters/
|           |-- __init__.py
|           |-- constraint_manager.py
|           `-- freecad/
|               |-- __init__.py
|               |-- freecad_adapter.py
|               `-- sketch_builder.py
|-- tests/
|   `-- FreeCAD regression documents (.FCStd)
|-- run_regression.py
|-- .gitignore
`-- README.md
```

### Core modules

| Module | Responsibility |
|---|---|
| `design_spec.py` | Defines and validates engineering dimensions. |
| `prompt_parser.py` | Extracts dimensions from supported text prompts. |
| `design_planner.py` | Converts specifications into CAD-independent design plans. |
| `constraint_manager.py` | Provides reusable FreeCAD sketch constraint operations. |
| `sketch_builder.py` | Creates and validates fully constrained rectangular sketches. |
| `freecad_adapter.py` | Builds the final parametric FreeCAD model. |
| `config.py` | Stores application configuration and engineering defaults. |

## Supported Input Formats

**Format 1 - Dimension sequence**

```text
Create a box 120 x 60 x 25 mm
```

The parser also supports the multiplication symbol:

```text
Create a box 120 × 60 × 25 mm
```

**Format 2 - Named dimensions**

```text
Create a box 120 mm length, 60 mm width, 25 mm height
```

The current parser supports these two dimension formats for rectangular blocks.

## Technology Stack

- Python
- FreeCAD 1.1
- FreeCAD PartDesign
- FreeCAD Sketcher
- Python dataclasses
- Regular expressions
- Git and GitHub

## Setup

### Requirements

- Windows
- Python
- FreeCAD 1.1 or a compatible FreeCAD installation
- Git (optional)

FreeCAD's Python modules must be available in the Python environment used to execute CAD operations.

**Note:** A standard Python virtual environment does not automatically provide the FreeCAD modules. FreeCAD-specific operations and regression tests should currently be executed through the FreeCAD Python environment or GUI Python Console.

### Running the regression suite

Open FreeCAD and activate its Python Console.

Set the project directory, replacing the example path with your actual project location:

```python
import os

os.environ["AI_CAD_ASSISTANT_ROOT"] = r"<PROJECT_ROOT>"
```

Execute the regression script:

```python
exec(compile(
    open(
        r"<PROJECT_ROOT>\run_regression.py",
        encoding="utf-8"
    ).read(),
    "run_regression.py",
    "exec"
))
```

The script reports individual test results and a final regression summary.

## Verification

The current regression suite contains 15 tests covering:

- Valid engineering specifications.
- Zero and negative dimensions.
- NaN and infinite values.
- Unsupported units.
- Invalid data types and missing dimensions.
- Design planning.
- Sketch generation and full constraint validation.
- Geometric constraint management.
- Invalid constraint rejection.
- Adapter-level input validation.
- Complete text-to-CAD model generation.

**Latest verified result: 15/15 tests passed.**

The complete workflow generated a valid rectangular solid with:

| Parameter | Value |
|---|---:|
| Length | 120 mm |
| Width | 60 mm |
| Height | 25 mm |
| Volume | 180,000 mm³ |
| Number of solids | 1 |

## Current Limitations

This is an early-stage prototype, not a general-purpose autonomous CAD system.

- Supports rectangular blocks only.
- Uses a limited, rule-based prompt grammar.
- Supports millimetres only.
- Requires FreeCAD for CAD model generation.
- Does not yet support arbitrary mechanical components, assemblies, drawings, or complex feature sequences.
- Does not currently use an LLM for prompt interpretation.

## Future Development

Potential development directions include:

1. Expanding natural-language interpretation.
2. Supporting additional parametric features such as cylinders, holes, slots, and fillets.
3. Developing a more general engineering design specification.
4. Improving geometric constraint selection and validation.
5. Supporting multi-feature PartDesign workflows.
6. Adding automated CAD quality checks.
7. Exploring AI-assisted design planning and model refinement.

## Motivation

The project explores how natural-language interfaces, structured engineering specifications, and parametric CAD systems can be combined to make mechanical design workflows more accessible and systematic.

It is being developed as an independent engineering project, with an emphasis on modular architecture, geometric correctness, editability, and validation.
