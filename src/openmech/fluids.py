"""Incompressible fluid calculations (SI units)."""
from ._validation import positive, real
from math import pi


def hydrostatic_pressure(density: float, depth: float, *, surface_pressure: float = 0,
                         g: float = 9.80665) -> float:
    """Pressure at a depth below a static liquid surface in Pa, same datum as surface_pressure."""
    return real(surface_pressure,"surface_pressure") + positive(density,"density")*positive(g,"g")*positive(depth,"depth",zero=True)


def pipe_area(diameter: float) -> float:
    """Cross-sectional area of a circular pipe (m²)."""
    return pi*positive(diameter,"diameter")**2/4


def volume_flow(area: float, velocity: float) -> float:
    """Volumetric flow rate (m³/s); velocity is a signed mean speed."""
    return positive(area,"area")*real(velocity,"velocity")


def reynolds_number(density: float, velocity: float, diameter: float, dynamic_viscosity: float) -> float:
    """Pipe Reynolds number ρ|V|D/μ; viscosity in Pa·s."""
    return positive(density,"density")*abs(real(velocity,"velocity"))*positive(diameter,"diameter")/positive(dynamic_viscosity,"dynamic_viscosity")


def laminar_darcy_factor(reynolds: float) -> float:
    """Darcy (not Fanning) friction factor 64/Re for fully developed laminar pipe flow."""
    re = positive(reynolds,"reynolds")
    if re >= 2300:
        raise ValueError("laminar model requires Re < 2300")
    return 64/re


def darcy_head_loss(friction_factor: float, length: float, diameter: float, velocity: float,
                    *, g: float = 9.80665) -> float:
    """Darcy–Weisbach major head loss (m). Supply the Darcy friction factor."""
    f, L = positive(friction_factor,"friction_factor",zero=True), positive(length,"length",zero=True)
    return f*L/positive(diameter,"diameter")*real(velocity,"velocity")**2/(2*positive(g,"g"))


def minor_head_loss(loss_coefficient: float, velocity: float, *, g: float = 9.80665) -> float:
    """Localized loss K V²/(2g) (m), using the associated reference velocity."""
    return positive(loss_coefficient,"loss_coefficient",zero=True)*real(velocity,"velocity")**2/(2*positive(g,"g"))


def outlet_pressure(p1: float, density: float, v1: float, v2: float, *,
                    z1: float = 0, z2: float = 0, pump_head: float = 0,
                    turbine_head: float = 0, loss_head: float = 0, g: float = 9.80665) -> float:
    """Extended Bernoulli equation; return p2 (Pa) on the same pressure datum as p1."""
    rho, g = positive(density,"density"), positive(g,"g")
    delta_ke = (real(v1,"v1")**2-real(v2,"v2")**2)/2
    head = (real(z1,"z1")-real(z2,"z2") + positive(pump_head,"pump_head",zero=True)
            -positive(turbine_head,"turbine_head",zero=True)-positive(loss_head,"loss_head",zero=True))
    return real(p1,"p1") + rho*(delta_ke+g*head)


def pump_power(density: float, flow_rate: float, head: float, *, efficiency: float = 1,
               g: float = 9.80665) -> float:
    """Required input power (W), for nonnegative flow and added head, 0 < efficiency ≤ 1."""
    eta = positive(efficiency,"efficiency")
    if eta > 1:
        raise ValueError("efficiency must be ≤ 1")
    return positive(density,"density")*positive(g,"g")*positive(flow_rate,"flow_rate",zero=True)*positive(head,"head",zero=True)/eta
