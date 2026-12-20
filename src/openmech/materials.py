"""Elementary mechanics of materials; use coherent SI units."""
from dataclasses import dataclass
from math import pi
from ._validation import positive, real


@dataclass(frozen=True)
class Section:
    """Area (m²), centroidal second moment (m⁴), and extreme-fiber distance (m)."""
    area: float
    inertia: float
    extreme_fiber: float

    @property
    def section_modulus(self) -> float:
        """Elastic section modulus in m³."""
        return self.inertia / self.extreme_fiber


def rectangle(width: float, height: float) -> Section:
    """Centroidal horizontal bending axis; width and height in metres."""
    b, h = positive(width, "width"), positive(height, "height")
    return Section(b*h, b*h**3/12, h/2)


def circle(diameter: float) -> Section:
    """Solid circle about a centroidal diameter; dimensions in metres."""
    d = positive(diameter, "diameter")
    return Section(pi*d**2/4, pi*d**4/64, d/2)


def hollow_circle(outer_diameter: float, inner_diameter: float) -> Section:
    """Concentric annulus about a centroidal diameter."""
    D = positive(outer_diameter, "outer_diameter")
    d = positive(inner_diameter, "inner_diameter", zero=True)
    if d >= D:
        raise ValueError("inner diameter must be less than outer diameter")
    return Section(pi*(D**2-d**2)/4, pi*(D**4-d**4)/64, D/2)


def axial_stress(force: float, area: float) -> float:
    """Average normal stress F/A in Pa; tension-positive."""
    return real(force, "force") / positive(area, "area")


def bending_stress(moment: float, y: float, inertia: float) -> float:
    """Flexure formula -My/I in Pa; y positive upward, sagging M positive."""
    return -real(moment, "moment") * real(y, "y") / positive(inertia, "inertia")


def torsional_shear(torque: float, radius: float, polar_inertia: float) -> float:
    """Circular shaft torsional shear Tr/J in Pa."""
    return real(torque, "torque")*positive(radius, "radius", zero=True)/positive(polar_inertia, "polar_inertia")


def axial_deformation(force: float, length: float, area: float, elastic_modulus: float) -> float:
    """Uniform prismatic axial deformation FL/(AE) in metres."""
    return (real(force, "force") * positive(length, "length")
            / (positive(area, "area") * positive(elastic_modulus, "elastic_modulus")))


def von_mises_plane_stress(sigma_x: float, sigma_y: float, tau_xy: float) -> float:
    """Von Mises equivalent stress for plane stress in Pa."""
    sx, sy, t = real(sigma_x, "sigma_x"), real(sigma_y, "sigma_y"), real(tau_xy, "tau_xy")
    return (sx*sx - sx*sy + sy*sy + 3*t*t)**0.5
