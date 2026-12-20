# OpenMech Toolkit

A lightweight, open-source Python toolkit for transparent mechanical engineering calculations.

OpenMech is intended for students, educators and developers who want reproducible calculations rather than opaque spreadsheets. It uses the Python standard library at runtime, has explicit SI units and sign conventions, and exposes the same calculations through Python and a command-line interface.

**Status:** initial educational release (v0.1.0). It is not a verified engineering design or safety certification tool.

![Example shear and moment diagrams](examples/beam_demo.svg)

*Example: a 6 m span with a 12 kN midpoint load and a 1 kN/m full-span uniform load.* 

## Features

| Module | Supported calculations |
|---|---|
| `beams` | Simply supported beam reactions, point and uniform loads, shear, bending moment, exact moment extrema |
| `diagrams` | Shear and bending-moment diagram export as CSV and SVG |
| `materials` | Section properties, axial/bending/torsional stress, axial deformation and plane-stress von Mises equivalent stress |
| `thermo` | Ideal-gas law, first law for closed systems, polytropic boundary work and steady-flow energy balance |
| `fluids` | Hydrostatic pressure, flow rate, Reynolds number, laminar Darcy factor, head losses, extended Bernoulli and pump power |
| `heat` | Plane-wall conduction, convection and idealized thermal radiation |
| `units` | Compatible unit conversions, including distinct absolute temperatures and temperature differences |

## Installation

Requirements: Python 3.10 or later and a Python installation with pip. The package has no third-party runtime dependencies. A build environment may need setuptools and wheel.

From the extracted source directory or cloned repository:

```bash
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install .
```

The initial release is provided as source; no PyPI publication is assumed. The project name should be checked for availability before a public package release.

## Quick start

### Beam analysis

A 6 m simply supported beam carries a 12 kN downward point load at its midpoint.

```python
from openmech.beams import Beam, PointLoad
from openmech.diagrams import write_csv, write_svg

beam = Beam(length=6, point_loads=(PointLoad(x=3, force=12000),))
print(beam.reactions)               # Reactions(left=6000.0, right=6000.0)
print(beam.moment(3))               # 18000.0 N·m
print(beam.shear(3, side="left"))   # 6000.0 N
print(beam.shear(3, side="right"))  # -6000.0 N
print(beam.moment_extrema())        # minimum and maximum, with coordinates

write_csv(beam, "beam.csv")
write_svg(beam, "beam.svg")
```

### Other calculations

```python
from openmech import materials, thermo, fluids, heat, units

section = materials.rectangle(width=0.1, height=0.2)
print(units.convert(materials.axial_stress(10_000, section.area), "Pa", "MPa"))
# 0.5 MPa (allow floating-point rounding)

print(thermo.ideal_gas_pressure(1, 287, 300, 0.861))
# approximately 100000 Pa

print(fluids.hydrostatic_pressure(1000, 5, g=9.81))
# 49050 Pa

print(heat.convection(10, 2, 60, 20))
# 800 W
```

### Command-line examples

```bash
openmech --help
openmech beam --length 6 --point 3 12000 --csv beam.csv --svg beam.svg
openmech beam --length 10 --point 2 5000 --udl 4 10 2000
openmech stress 1000 0.001
openmech convert 32 F C
openmech ideal-gas 1 287 300 0.861
openmech reynolds 1000 0.1 0.01 0.001
openmech conduction 0.5 10 0.1 30 20
```

Commands return JSON; optional beam exports create portable, editable data and a standalone visual.

## Documentation

- [API reference, units, formulas and limitations](docs/API.md)
- [Arabic quick start](docs/QUICKSTART_AR.md)
- [Contribution guide](CONTRIBUTING.md)
- [Release history](CHANGELOG.md)
- [Reporting security issues](SECURITY.md)

## Run tests

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

Or run without installing (Bash):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Tests include independent worked examples, equilibrium checks, one-sided shear limits, invalid inputs, and CSV/SVG command-line export. GitHub Actions is configured for Python 3.10, 3.11, 3.12 and 3.13; these workflows run after the repository is hosted.

## Scope and limitations

Inputs and outputs use SI units unless otherwise stated. Idealized models assume the conditions in their corresponding documentation. Beam analysis covers a straight simply supported span with vertical point loads and piecewise uniform loads only. It does not model applied couples, overhangs, deflections, indeterminate supports or contact uplift. Thermodynamic gas models do not replace real-fluid property tables.

OpenMech does not perform code compliance, uncertainty analysis or automatically validate physical suitability. Independently verify any result before using it in real-world engineering or other safety-critical work.

## Contributing

Corrections, independently checkable examples and new documented calculation modules are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes.

## License

MIT — see [LICENSE](LICENSE).
