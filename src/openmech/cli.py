"""Command-line entry point for OpenMech Toolkit."""
import argparse
import json
from dataclasses import asdict
from . import __version__, beams, fluids, heat, materials, thermo, units
from .diagrams import write_csv, write_svg


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="openmech",description="Educational mechanical engineering calculations (SI).")
    p.add_argument("--version",action="version",version=__version__)
    cmd = p.add_subparsers(dest="command",required=True)
    b = cmd.add_parser("beam",help="Simply supported beam reactions and moment extrema")
    b.add_argument("--length",required=True,type=float,help="span (m)")
    b.add_argument("--point",action="append",type=float,nargs=2,default=[],metavar=("X","FORCE"),help="position (m), downward force (N); repeatable")
    b.add_argument("--udl",action="append",type=float,nargs=3,default=[],metavar=("START","END","INTENSITY"),help="start/end (m), downward intensity (N/m); repeatable")
    b.add_argument("--csv",metavar="PATH",help="optional CSV export")
    b.add_argument("--svg",metavar="PATH",help="optional SVG export")
    c = cmd.add_parser("convert",help="Convert compatible units")
    c.add_argument("value",type=float)
    c.add_argument("source",choices=units.supported_units())
    c.add_argument("target",choices=units.supported_units())
    s = cmd.add_parser("stress",help="Average axial stress (Pa)")
    s.add_argument("force",type=float,help="N")
    s.add_argument("area",type=float,help="m²")
    t = cmd.add_parser("ideal-gas",help="Ideal gas pressure (Pa)")
    for name, desc in (("mass","kg"),("gas_constant","J/(kg K)"),("temperature","K"),("volume","m³")):
        t.add_argument(name,type=float,help=desc)
    r = cmd.add_parser("reynolds",help="Pipe Reynolds number")
    for name, desc in (("density","kg/m³"),("velocity","m/s"),("diameter","m"),("viscosity","Pa·s")):
        r.add_argument(name,type=float,help=desc)
    h = cmd.add_parser("conduction",help="Plane wall conduction (W)")
    for name, desc in (("conductivity","W/(m K)"),("area","m²"),("thickness","m"),("t_hot","first-side temperature"),("t_cold","second-side temperature")):
        h.add_argument(name,type=float,help=desc)
    return p


def main(argv: list[str] | None = None) -> None:
    p = parser()
    a = p.parse_args(argv)
    try:
        if a.command == "beam":
            beam = beams.simply_supported(a.length,point_loads=[beams.PointLoad(*x) for x in a.point],
                                          uniform_loads=[beams.UniformLoad(*x) for x in a.udl])
            minimum, maximum = beam.moment_extrema()
            result = {"reactions_N":asdict(beam.reactions),
                      "minimum_moment":{"x_m":minimum.x,"value_Nm":minimum.value},
                      "maximum_moment":{"x_m":maximum.x,"value_Nm":maximum.value}}
            if a.csv:
                write_csv(beam,a.csv)
            if a.svg:
                write_svg(beam,a.svg)
        elif a.command == "convert":
            result = {"value":units.convert(a.value,a.source,a.target),"unit":a.target}
        elif a.command == "stress":
            result = {"value":materials.axial_stress(a.force,a.area),"unit":"Pa"}
        elif a.command == "ideal-gas":
            result = {"value":thermo.ideal_gas_pressure(a.mass,a.gas_constant,a.temperature,a.volume),"unit":"Pa"}
        elif a.command == "reynolds":
            result = {"value":fluids.reynolds_number(a.density,a.velocity,a.diameter,a.viscosity),"unit":"dimensionless"}
        elif a.command == "conduction":
            result = {"value":heat.plane_wall_conduction(a.conductivity,a.area,a.thickness,a.t_hot,a.t_cold),"unit":"W"}
        print(json.dumps(result,indent=2,allow_nan=False))
    except (ValueError, OverflowError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
