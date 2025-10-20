from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class Model:
    name: str
    body: List[Any]


@dataclass
class Assignment:
    name: str
    expr: Any


@dataclass
class ImportDataset:
    alias: str
    path: str


@dataclass
class Simulate:
    years: int


@dataclass
class Plot:
    variable: str
    target: str  # currently only "time"


@dataclass
class GenerateReport:
    format: str  # "pdf" or "md"


# Expressions

@dataclass
class Number:
    value: float


@dataclass
class Identifier:
    name: str


@dataclass
class BinaryOp:
    op: str
    left: Any
    right: Any


@dataclass
class UnaryOp:
    op: str
    operand: Any


@dataclass
class FunctionCall:
    name: str
    args: List[Any]
    kwargs: Dict[str, Any]


@dataclass
class IndexAccess:
    name: str
    offset: int  # negative for lag, positive for lead


