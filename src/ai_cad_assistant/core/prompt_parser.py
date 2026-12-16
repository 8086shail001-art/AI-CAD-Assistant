
"""
Natural-language prompt parser.

Converts simple user descriptions
into structured engineering dimensions.
"""

import re

from ai_cad_assistant.core.design_spec import BoxSpec


def parse_box_prompt(prompt: str) -> BoxSpec:
    """Extract length, width and height from a box prompt."""

    text = prompt.lower()

    # Format 1: 150 x 75 x 30 mm
    xyz_pattern = (
        r"(\d+(?:\.\d+)?)\s*[x×]\s*"
        r"(\d+(?:\.\d+)?)\s*[x×]\s*"
        r"(\d+(?:\.\d+)?)\s*mm\b"
    )

    match = re.search(xyz_pattern, text)

    if match:
        length, width, height = map(float, match.groups())

    else:
        # Format 2: 150 mm length, 75 mm width, 30 mm height
        named_pattern = (
            r"(\d+(?:\.\d+)?)\s*mm\s*(?:long|length)"
            r".*?"
            r"(\d+(?:\.\d+)?)\s*mm\s*(?:wide|width)"
            r".*?"
            r"(\d+(?:\.\d+)?)\s*mm\s*(?:high|height)"
        )

        match = re.search(named_pattern, text)

        if not match:
            raise ValueError(
                "Could not understand dimensions. "
                "Specify length, width and height in mm."
            )

        length, width, height = map(float, match.groups())

    return BoxSpec(
        length=length,
        width=width,
        height=height
    )
