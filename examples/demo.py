"""Runnable example spanning the main modules."""
from openmech import beams, fluids, heat, materials, thermo, units
from openmech.diagrams import write_csv, write_svg

beam = beams.Beam(6, point_loads=(beams.PointLoad(3, 12_000),),
                  uniform_loads=(beams.UniformLoad(0, 6, 1_000),))
print("Support reactions (N):", beam.reactions)
print("Maximum moment:", beam.moment_extrema()[1], "N·m")
section = materials.rectangle(0.10, 0.20)
sigma_top = materials.bending_stress(beam.moment(3), section.extreme_fiber, section.inertia)
print("Top fiber stress:", units.convert(sigma_top, "Pa", "MPa"), "MPa")
print("Ideal gas pressure:", thermo.ideal_gas_pressure(1, 287, 300, 0.861), "Pa")
print("Hydrostatic pressure:", fluids.hydrostatic_pressure(1000, 5, g=9.81), "Pa")
print("Convection:", heat.convection(10, 2, 60, 20), "W")
write_csv(beam, "beam_demo.csv")
write_svg(beam, "beam_demo.svg")
