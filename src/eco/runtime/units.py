from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class Unit:
    label: str

    def __mul__(self, other: "Unit") -> "Unit":
        if self.label == "1":
            return other
        if other.label == "1":
            return self
        return Unit(f"{self.label}*{other.label}")

    def __truediv__(self, other: "Unit") -> "Unit":
        if other.label == "1":
            return self
        return Unit(f"{self.label}/{other.label}")


ONE = Unit("1")


class Quantity:
    def __init__(self, value: float, unit: Unit = ONE):
        self.value = float(value)
        self.unit = unit

    def __repr__(self) -> str:
        return f"Quantity({self.value}, {self.unit.label})"

    # arithmetic
    def _coerce(self, other: float | "Quantity") -> tuple[float, Unit]:
        if isinstance(other, Quantity):
            if other.unit.label != self.unit.label:
                raise TypeError(f"Unit mismatch: {self.unit.label} vs {other.unit.label}")
            return other.value, self.unit
        return float(other), self.unit

    def __add__(self, other: float | "Quantity") -> "Quantity":
        v, _ = self._coerce(other)
        return Quantity(self.value + v, self.unit)

    def __sub__(self, other: float | "Quantity") -> "Quantity":
        v, _ = self._coerce(other)
        return Quantity(self.value - v, self.unit)

    def __mul__(self, other: float | "Quantity") -> "Quantity":
        if isinstance(other, Quantity):
            return Quantity(self.value * other.value, self.unit * other.unit)
        return Quantity(self.value * float(other), self.unit)

    def __truediv__(self, other: float | "Quantity") -> "Quantity":
        if isinstance(other, Quantity):
            return Quantity(self.value / other.value, self.unit / other.unit)
        return Quantity(self.value / float(other), self.unit)

    def __pow__(self, power: float) -> "Quantity":
        # naive: ignore unit exponents for non-integer powers to keep MVP simple
        return Quantity(self.value ** float(power), self.unit if float(power) == 1 else ONE)

    # convenience
    def to_float(self) -> float:
        return self.value


# predefined economic units (MVP)
USD_BILLION = Unit("USD_billion")
PERCENT = Unit("percent")
INDEX = Unit("index")








