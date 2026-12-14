
"""
Structured engineering design specification.
"""

from dataclasses import dataclass


@dataclass
class BoxSpec:
    """Defines a rectangular box using engineering dimensions."""

    length: float
    width: float
    height: float
    units: str = "mm"

    def validate(self):
        """Check whether the dimensions are valid."""

        if self.length <= 0:
            raise ValueError("Length must be greater than zero.")

        if self.width <= 0:
            raise ValueError("Width must be greater than zero.")

        if self.height <= 0:
            raise ValueError("Height must be greater than zero.")

        if self.units != "mm":
            raise ValueError("Currently, only millimetres are supported.")

        return True
