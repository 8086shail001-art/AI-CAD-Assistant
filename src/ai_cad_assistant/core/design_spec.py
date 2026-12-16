
"""
Structured engineering design specification.
"""

import math
from dataclasses import dataclass


@dataclass
class BoxSpec:
    length: float
    width: float
    height: float
    units: str = "mm"

    def validate(self):
        """Validate box dimensions and supported units."""

        dimensions = {
            "Length": self.length,
            "Width": self.width,
            "Height": self.height,
        }

        for name, value in dimensions.items():
            if isinstance(value, bool):
                raise ValueError(
                    f"{name} must be a numeric dimension."
                )

            try:
                finite = math.isfinite(value)
            except (TypeError, ValueError, OverflowError):
                raise ValueError(
                    f"{name} must be a valid numeric dimension."
                )

            if not finite:
                raise ValueError(
                    f"{name} must be a finite number."
                )

            if value <= 0:
                raise ValueError(
                    f"{name} must be greater than zero."
                )

        if self.units != "mm":
            raise ValueError(
                "Currently, only millimetres are supported."
            )

        return True
