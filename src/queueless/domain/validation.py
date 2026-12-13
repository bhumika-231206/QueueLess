"""Small, strict validators shared by the framework-independent contracts."""

import math
from datetime import datetime, timedelta
from enum import Enum


class ContractError(ValueError):
    """A supplied value violates a QueueLess data contract."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def identifier(value: object, field: str) -> None:
    require(
        isinstance(value, str) and bool(value) and value == value.strip(),
        f"{field}: expected a nonblank string without surrounding whitespace",
    )


def count(value: object, field: str, minimum: int = 0) -> None:
    require(type(value) is int and value >= minimum, f"{field}: invalid integer")


def number(value: object, field: str, *, positive: bool = False) -> None:
    require(type(value) in (int, float), f"{field}: expected a number")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    require(finite, f"{field}: expected a finite number")
    require(value > 0 if positive else value >= 0, f"{field}: invalid magnitude")


def utc(value: object, field: str) -> None:
    require(isinstance(value, datetime), f"{field}: expected datetime")
    require(value.utcoffset() == timedelta(0), f"{field}: expected aware UTC datetime")


def enum_value(value: object, kind: type[Enum], field: str) -> None:
    require(isinstance(value, kind), f"{field}: expected {kind.__name__}")


def typed_tuple(value: object, kind: type, field: str) -> None:
    require(isinstance(value, tuple), f"{field}: expected immutable tuple")
    require(all(isinstance(item, kind) for item in value), f"{field}: invalid item")


def unique(values: tuple[object, ...], field: str) -> None:
    require(len(values) == len(set(values)), f"{field}: duplicate identifier/value")
