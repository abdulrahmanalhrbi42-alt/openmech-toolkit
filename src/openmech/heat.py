"""Basic steady-state heat transfer in SI units."""
from ._validation import positive, real

STEFAN_BOLTZMANN = 5.670374419e-8


def plane_wall_conduction(conductivity: float, area: float, thickness: float, t_hot: float, t_cold: float) -> float:
    """Heat rate (W), positive from first side to second, constant k and 1D steady state."""
    return positive(conductivity,"conductivity")*positive(area,"area")*(real(t_hot,"t_hot")-real(t_cold,"t_cold"))/positive(thickness,"thickness")


def convection(coefficient: float, area: float, surface_temp: float, fluid_temp: float) -> float:
    """Heat rate (W) from surface to fluid, using Newton's law of cooling."""
    return positive(coefficient,"coefficient",zero=True)*positive(area,"area")*(real(surface_temp,"surface_temp")-real(fluid_temp,"fluid_temp"))


def radiation(emissivity: float, area: float, surface_kelvin: float, surroundings_kelvin: float) -> float:
    """Net radiation to large isothermal surroundings (W), diffuse gray surface, view factor 1."""
    e = positive(emissivity,"emissivity",zero=True)
    if e > 1:
        raise ValueError("emissivity must be ≤ 1")
    a = positive(area,"area")
    t1 = positive(surface_kelvin,"surface_kelvin",zero=True)
    t2 = positive(surroundings_kelvin,"surroundings_kelvin",zero=True)
    return e*STEFAN_BOLTZMANN*a*(t1**4-t2**4)
