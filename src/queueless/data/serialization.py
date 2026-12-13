"""Strict JSON/domain codecs and canonical logical serialization."""

import hashlib
import json
import math
import types
from dataclasses import fields, is_dataclass
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path
from typing import Union, get_args, get_origin, get_type_hints

from queueless.domain.validation import ContractError, require


def encode(value: object) -> object:
    if is_dataclass(value):
        return {f.name: encode(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return value.isoformat(timespec="microseconds").replace("+00:00", "Z")
    if isinstance(value, (tuple, list)):
        return [encode(v) for v in value]
    if isinstance(value, dict):
        return {key: encode(v) for key, v in value.items()}
    return value


def canonical(value: object) -> bytes:
    def normalize(v: object) -> object:
        if isinstance(v, dict):
            return {k: normalize(x) for k, x in v.items()}
        if isinstance(v, list):
            return [normalize(x) for x in v]
        if type(v) is float and math.isfinite(v) and v.is_integer():
            return int(v)
        return v

    return json.dumps(
        normalize(encode(value)),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def digest(value: object) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def decode(kind: type, value: object, path: str = "record") -> object:
    origin, args = get_origin(kind), get_args(kind)
    if origin in (types.UnionType, Union):
        if value is None and type(None) in args:
            return None
        candidates = [t for t in args if t is not type(None)]
        require(len(candidates) == 1, f"{path}: unsupported union")
        return decode(candidates[0], value, path)
    if origin is tuple:
        require(isinstance(value, list), f"{path}: expected JSON array")
        return tuple(
            decode(args[0], item, f"{path}[{i}]") for i, item in enumerate(value)
        )
    if is_dataclass(kind):
        require(isinstance(value, dict), f"{path}: expected object")
        hints = get_type_hints(kind)
        require(
            set(value) == set(hints),
            f"{path}: missing/unknown fields: {set(value) ^ set(hints)}",
        )
        return kind(
            **{
                name: decode(t, value[name], f"{path}.{name}")
                for name, t in hints.items()
            }
        )
    if isinstance(kind, type) and issubclass(kind, Enum):
        require(type(value) is str, f"{path}: expected enum string")
        try:
            return kind(value)
        except ValueError as error:
            raise ContractError(f"{path}: unknown enum value") from error
    if kind is datetime:
        require(
            isinstance(value, str) and value.endswith("Z"),
            f"{path}: expected UTC timestamp ending in Z",
        )
        try:
            result = datetime.fromisoformat(value[:-1] + "+00:00")
        except ValueError as error:
            raise ContractError(f"{path}: invalid timestamp") from error
        require(result.tzinfo == UTC, f"{path}: UTC required")
        # Prevent silent sub-microsecond truncation by the Python parser.
        require(
            value == encode(result), f"{path}: use fixed six-digit UTC microseconds"
        )
        return result
    if kind is float:
        require(
            type(value) in (int, float) and math.isfinite(value),
            f"{path}: finite number required",
        )
        return value
    require(kind in (str, int, bool) and type(value) is kind, f"{path}: wrong type")
    return value


def read_json(path: Path) -> dict:
    def pairs(items: list[tuple[str, object]]) -> dict:
        result = {}
        for key, value in items:
            require(key not in result, f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid(value: str) -> None:
        raise ContractError(f"nonfinite JSON token: {value}")

    value = json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=pairs,
        parse_constant=invalid,
    )
    require(isinstance(value, dict), "JSON root must be an object")
    return value


def write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(encode(value), indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
