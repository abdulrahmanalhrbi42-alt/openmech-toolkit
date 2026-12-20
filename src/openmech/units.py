"""Explicit scalar unit conversions. Temperatures are absolute, not intervals."""
from ._validation import real

# Each entry: dimension, multiplicative scale to SI, additive SI offset.
_UNITS = {
    "m": ("length", 1, 0), "mm": ("length", 0.001, 0),
    "cm": ("length", 0.01, 0), "in": ("length", 0.0254, 0),
    "ft": ("length", 0.3048, 0),
    "m2": ("area", 1, 0), "mm2": ("area", 1e-6, 0),
    "cm2": ("area", 1e-4, 0), "in2": ("area", 0.0254**2, 0),
    "m3": ("volume", 1, 0), "L": ("volume", 0.001, 0),
    "ft3": ("volume", 0.3048**3, 0),
    "kg": ("mass", 1, 0), "g": ("mass", 0.001, 0),
    "N": ("force", 1, 0), "kN": ("force", 1000, 0),
    "lbf": ("force", 4.4482216152605, 0),
    "Pa": ("pressure", 1, 0), "kPa": ("pressure", 1000, 0),
    "MPa": ("pressure", 1e6, 0), "GPa": ("pressure", 1e9, 0),
    "bar": ("pressure", 1e5, 0), "psi": ("pressure", 6894.757293168, 0),
    "J": ("energy", 1, 0), "kJ": ("energy", 1000, 0),
    "Wh": ("energy", 3600, 0), "kWh": ("energy", 3.6e6, 0),
    "W": ("power", 1, 0), "kW": ("power", 1000, 0),
    "m/s": ("speed", 1, 0), "km/h": ("speed", 1/3.6, 0),
    "ft/s": ("speed", 0.3048, 0),
    "m3/s": ("flow", 1, 0), "L/s": ("flow", 0.001, 0),
    "L/min": ("flow", 0.001/60, 0),
    "N*m": ("moment", 1, 0), "kN*m": ("moment", 1000, 0),
    "lbf*ft": ("moment", 4.4482216152605*0.3048, 0),
    "K": ("temperature", 1, 0), "C": ("temperature", 1, 273.15),
    "F": ("temperature", 5/9, 273.15 - 32*5/9),
    "delta_K": ("temperature_difference", 1, 0),
    "delta_C": ("temperature_difference", 1, 0),
    "delta_F": ("temperature_difference", 5/9, 0),
}


def convert(value: float, source: str, target: str) -> float:
    """Convert compatible units; reject incompatible dimensions and subzero Kelvin."""
    value = real(value, "value")
    try:
        dim1, factor1, offset1 = _UNITS[source]
        dim2, factor2, offset2 = _UNITS[target]
    except KeyError as exc:
        raise ValueError(f"unknown unit: {exc.args[0]}") from exc
    if dim1 != dim2:
        raise ValueError(f"incompatible units: {source} and {target}")
    si = value * factor1 + offset1
    if dim1 == "temperature":
        if si < -1e-12:
            raise ValueError("absolute temperature cannot be below 0 K")
        si = max(0.0, si)
    return (si - offset2) / factor2


def supported_units() -> tuple[str, ...]:
    """List supported unit symbols."""
    return tuple(sorted(_UNITS))
