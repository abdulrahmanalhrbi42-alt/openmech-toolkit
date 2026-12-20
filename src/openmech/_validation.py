"""Shared validation for real-valued scalar inputs."""
from math import isfinite
from numbers import Real


def real(value: float, name: str) -> float:
    """Require a finite real number (booleans are not numeric inputs)."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite real number")
    try:
        result = float(value)
    except (OverflowError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite real number") from exc
    if not isfinite(result):
        raise ValueError(f"{name} must be a finite real number")
    return result


def positive(value: float, name: str, *, zero: bool = False) -> float:
    result = real(value, name)
    if result < 0 or (result == 0 and not zero):
        kind = "nonnegative" if zero else "positive"
        raise ValueError(f"{name} must be {kind}")
    return result
