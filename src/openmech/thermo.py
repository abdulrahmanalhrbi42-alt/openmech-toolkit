"""Introductory thermodynamics with explicit sign conventions and SI units."""
from ._validation import positive, real
from math import log


def closed_system_energy(heat_in: float, heat_out: float, work_in: float, work_out: float,
                         *, delta_ke: float = 0, delta_pe: float = 0) -> float:
    """Return internal-energy change (J), from Qnet - Wnet = ΔU + ΔKE + ΔPE."""
    qi, qo, wi, wo = (positive(x, name, zero=True) for x, name in
                      ((heat_in, "heat_in"), (heat_out, "heat_out"),
                       (work_in, "work_in"), (work_out, "work_out")))
    return qi-qo+wi-wo-real(delta_ke, "delta_ke")-real(delta_pe, "delta_pe")


def ideal_gas_pressure(mass: float, gas_constant: float, temperature: float, volume: float) -> float:
    """Absolute pressure (Pa), with kg, J/(kg K), K and m³."""
    return positive(mass, "mass")*positive(gas_constant, "gas_constant")*positive(temperature, "temperature")/positive(volume, "volume")


def ideal_gas_temperature(pressure: float, volume: float, mass: float, gas_constant: float) -> float:
    """Absolute temperature in K; P must be absolute."""
    return positive(pressure, "pressure")*positive(volume, "volume")/(positive(mass, "mass")*positive(gas_constant, "gas_constant"))


def ideal_gas_volume(mass: float, gas_constant: float, temperature: float, pressure: float) -> float:
    """Volume in m³; pressure is absolute."""
    return positive(mass, "mass")*positive(gas_constant, "gas_constant")*positive(temperature, "temperature")/positive(pressure, "pressure")


def polytropic_work(p1: float, v1: float, p2: float, v2: float, n: float, *, rtol: float = 1e-8) -> float:
    """Boundary work (J), positive for expansion, for a quasi-static PV^n process.

    Pressures are absolute (Pa); volumes are total (m³). For n=1 use
    P1 V1 ln(V2/V1). Reject endpoints inconsistent with the specified process,
    within rtol. The stable expression avoids cancellation near n=1.
    """
    from math import expm1, isclose
    p1, v1, p2, v2 = (positive(x, k) for x, k in ((p1,"p1"),(v1,"v1"),(p2,"p2"),(v2,"v2")))
    n, rtol = real(n, "n"), positive(rtol, "rtol", zero=True)
    log_ratio = log(v2)-log(v1)
    if not isclose(log(p2)-log(p1), -n*log_ratio, rel_tol=rtol, abs_tol=rtol):
        raise ValueError("endpoints do not satisfy PV^n = constant")
    a = 1-n
    return p1*v1*log_ratio if a == 0 else p1*v1*expm1(a*log_ratio)/a


def steady_flow_heat(mass_flow: float, h1: float, h2: float, *,
                     work_out: float = 0, v1: float = 0, v2: float = 0,
                     z1: float = 0, z2: float = 0, g: float = 9.80665) -> float:
    """Net heat rate (W) into a one-inlet/one-outlet steady-flow system.

    Enthalpies J/kg, velocities m/s, heights m, work_out in W (signed).
    """
    m = positive(mass_flow, "mass_flow", zero=True)
    dh = real(h2, "h2") - real(h1, "h1")
    dke = (positive(v2,"v2",zero=True)**2-positive(v1,"v1",zero=True)**2)/2
    dpe = positive(g,"g")*(real(z2,"z2")-real(z1,"z1"))
    return m*(dh+dke+dpe)+real(work_out,"work_out")
