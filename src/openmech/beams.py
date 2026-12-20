"""Exact shear and moment for simply supported beams with vertical loads.

SI units; downward applied loads are positive, upward reactions and sagging
moment are positive. No applied couples, overhangs, or indeterminate supports.
"""
from dataclasses import dataclass
from math import fsum
from typing import Iterable
from ._validation import positive, real


@dataclass(frozen=True)
class PointLoad:
    x: float
    force: float


@dataclass(frozen=True)
class UniformLoad:
    start: float
    end: float
    intensity: float


@dataclass(frozen=True)
class Reactions:
    left: float
    right: float


@dataclass(frozen=True)
class BeamValue:
    x: float
    value: float


@dataclass(frozen=True)
class DiagramPoint:
    x: float
    shear: float
    moment: float


@dataclass(frozen=True)
class Beam:
    """Simply supported beam with pin at x=0 and roller at x=length."""

    length: float
    point_loads: tuple[PointLoad, ...] = ()
    uniform_loads: tuple[UniformLoad, ...] = ()

    def __post_init__(self) -> None:
        length = positive(self.length, "length")
        object.__setattr__(self, "length", length)
        points = tuple(PointLoad(real(p.x,"load position"), real(p.force,"force")) for p in self.point_loads)
        uniforms = tuple(UniformLoad(real(u.start,"start"), real(u.end,"end"), real(u.intensity,"intensity"))
                         for u in self.uniform_loads)
        if any(not 0 <= p.x <= length for p in points):
            raise ValueError("point load must lie on the beam")
        if any(not 0 <= u.start < u.end <= length for u in uniforms):
            raise ValueError("uniform load must have 0 <= start < end <= length")
        object.__setattr__(self, "point_loads", points)
        object.__setattr__(self, "uniform_loads", uniforms)

    @property
    def reactions(self) -> Reactions:
        """Vertical support reactions in newtons."""
        forces = [p.force for p in self.point_loads]
        forces.extend(u.intensity*(u.end-u.start) for u in self.uniform_loads)
        about_left = [p.force*p.x for p in self.point_loads]
        about_left.extend(u.intensity*(u.end-u.start)*(u.start+u.end)/2 for u in self.uniform_loads)
        right = fsum(about_left)/self.length
        return Reactions(fsum(forces)-right, right)

    def _coordinate(self, x: float) -> float:
        x = real(x,"x")
        if not 0 <= x <= self.length:
            raise ValueError("x must lie on the beam")
        return x

    def shear(self, x: float, *, side: str = "right") -> float:
        """Internal shear V (N); at concentrated loads choose left or right limit."""
        x = self._coordinate(x)
        if side not in ("left", "right"):
            raise ValueError("side must be 'left' or 'right'")
        # Exterior limits at the end supports.
        if (x == 0 and side == "left") or (x == self.length and side == "right"):
            return 0.0
        r = self.reactions
        terms = [r.left]
        terms.extend(-p.force for p in self.point_loads if p.x < x or (p.x == x and side == "right"))
        terms.extend(-u.intensity*max(0.0, min(x,u.end)-u.start) for u in self.uniform_loads)
        return fsum(terms)

    def moment(self, x: float) -> float:
        """Internal bending moment M (N·m); continuous with supported load types."""
        x = self._coordinate(x)
        if x == 0 or x == self.length:
            return 0.0
        terms = [self.reactions.left*x]
        terms.extend(-p.force*max(0.0,x-p.x) for p in self.point_loads)
        for u in self.uniform_loads:
            loaded_length = max(0.0, min(x,u.end)-u.start)
            if loaded_length:
                terms.append(-u.intensity*loaded_length*(x-u.start-loaded_length/2))
        return fsum(terms)

    def breakpoints(self) -> tuple[float, ...]:
        """Endpoints and all load discontinuities."""
        return tuple(sorted({0.0,self.length,*(p.x for p in self.point_loads),
                             *(u.start for u in self.uniform_loads),*(u.end for u in self.uniform_loads)}))

    def moment_extrema(self) -> tuple[BeamValue, BeamValue]:
        """Return (minimum, maximum); ties use the earliest coordinate.

        Examine interval endpoints plus every interior zero of V; between
        breakpoints, V is linear and M is quadratic.
        """
        cuts = self.breakpoints()
        candidates = set(cuts)
        for a,b in zip(cuts,cuts[1:]):
            mid = (a+b)/2
            slope = -fsum(u.intensity for u in self.uniform_loads if u.start < mid < u.end)
            if slope:
                root = a-self.shear(a,side="right")/slope
                if a < root < b:
                    candidates.add(root)
        values = [BeamValue(x,self.moment(x)) for x in sorted(candidates)]
        return min(values,key=lambda q:q.value), max(values,key=lambda q:q.value)

    def diagram(self, samples: int = 101) -> tuple[DiagramPoint, ...]:
        """Sample SFD/BMD points, preserving both sides of each shear jump."""
        if isinstance(samples,bool) or not isinstance(samples,int) or not 2 <= samples <= 10001:
            raise ValueError("samples must be an integer from 2 to 10001")
        xs = {self.length*i/(samples-1) for i in range(1,samples-1)}
        xs.update(self.breakpoints())
        xs.update(v.x for v in self.moment_extrema())
        result = []
        for x in sorted(xs):
            left, right = self.shear(x,side="left"),self.shear(x,side="right")
            m = self.moment(x)
            result.append(DiagramPoint(x,left,m))
            if left != right:
                result.append(DiagramPoint(x,right,m))
        return tuple(result)


def simply_supported(length: float, *, point_loads: Iterable[PointLoad] = (),
                     uniform_loads: Iterable[UniformLoad] = ()) -> Beam:
    """Convenience constructor accepting any iterable of loads."""
    return Beam(length,tuple(point_loads),tuple(uniform_loads))
