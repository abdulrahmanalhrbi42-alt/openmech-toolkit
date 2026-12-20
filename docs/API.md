# API reference and model conventions

All numerical function arguments and results are in coherent SI units unless stated. Functions accept ordinary finite real numbers (not booleans). Invalid input usually raises `ValueError`. Floating-point rounding is expected. Inputs of extreme magnitude may overflow; this is not an arbitrary-precision calculator.

## Beams

`Beam(length, point_loads=(), uniform_loads=())` places supports at x = 0 and x = length. Positive applied forces and distributed intensities act downward; upward loads are negative. Positive moment is sagging. Distances are m, forces N, distributed loads N/m, moments N·m.

| Object / method | Explanation |
|---|---|
| `PointLoad(x, force)` | Concentrated vertical load |
| `UniformLoad(start, end, intensity)` | Constant intensity on a nonzero interval |
| `beam.reactions` | `Reactions(left, right)` from force and moment equilibrium |
| `beam.shear(x, side="right")` | Shear just to the right or left of x, including end jumps |
| `beam.moment(x)` | Continuous internal moment |
| `beam.breakpoints()` | Supports and load-change locations |
| `beam.moment_extrema()` | Pair (minimum, maximum) of `BeamValue(x, value)` |
| `beam.diagram(samples=101)` | Ordered `DiagramPoint(x, shear, moment)` values; duplicates at shear jumps |
| `simply_supported(length, point_loads=(), uniform_loads=())` | Keyword-only load iterables, convenient constructor |
| `diagrams.write_csv(beam, path, samples=101)` | CSV columns x_m, shear_N, moment_Nm |
| `diagrams.write_svg(beam, path, samples=301)` | SVG diagrams labeled in kN and kN·m |

For downward concentrated loads P at position a and uniform load w over [s,e]:

- R_B = [Σ(P a) + Σ(w(e−s)(s+e)/2)] / L
- R_A = ΣP + Σ(w(e−s)) − R_B
- c = max(0, min(x,e)−s); the uniform load contribution to shear is −wc, and to moment is −wc(x−s−c/2).
- dM/dx = V between discontinuities; exact extrema are found at load breakpoints and zero-shear locations. The displayed curve is sampled, not a symbolic plot.

Supports are modeled as ideal bilateral vertical constraints mathematically. Negative support reactions indicate a downward support force; if physical contact cannot provide that force, the model is unsuitable. No axial load, applied couple, overhang, deflection or indeterminate support analysis is included.

## Materials

Dimensions m, stress Pa, area m², area moment of inertia m⁴, torque N·m and modulus Pa.

| Function | Formula / result |
|---|---|
| `rectangle(width, height)` | Area bh; I = bh³/12 about horizontal centroidal axis; extreme fiber c=h/2 |
| `circle(diameter)` | Area πd²/4; I=πd⁴/64 about centroidal diameter; c=d/2 |
| `hollow_circle(outer_diameter, inner_diameter)` | Area π(D²−d²)/4; I=π(D⁴−d⁴)/64; c=D/2 |
| `Section.section_modulus` | I/c in m³ |
| `axial_stress(force, area)` | σ=F/A; tension positive |
| `bending_stress(moment, y, inertia)` | σ=−My/I; y positive up, M sagging positive |
| `torsional_shear(torque, radius, polar_inertia)` | τ=Tr/J, circular elastic shafts only |
| `axial_deformation(force, length, area, elastic_modulus)` | δ=FL/(AE), uniform prismatic linear-elastic bar |
| `von_mises_plane_stress(sigma_x, sigma_y, tau_xy)` | √(σx²−σxσy+σy²+3τxy²) |

These elementary stress formulas are not applicable to stress concentrations, nonlinear behavior, buckling or fracture without further analysis.

## Thermodynamics

Pressure Pa (absolute for ideal-gas and polytropic equations), total volume m³, temperature K, mass kg, gas constant J/(kg·K), total energies J, specific enthalpies J/kg, energy rates W.

| Function | Model |
|---|---|
| `closed_system_energy(heat_in, heat_out, work_in, work_out, delta_ke=0, delta_pe=0)` | ΔU = Qin−Qout+Win−Wout−ΔKE−ΔPE; unsigned heat/work magnitudes |
| `ideal_gas_pressure(mass, gas_constant, temperature, volume)` | P=mRT/V |
| `ideal_gas_temperature(pressure, volume, mass, gas_constant)` | T=PV/(mR) |
| `ideal_gas_volume(mass, gas_constant, temperature, pressure)` | V=mRT/P |
| `polytropic_work(p1, v1, p2, v2, n, rtol=1e-8)` | W=(P₂V₂−P₁V₁)/(1−n) when n≠1; W=P₁V₁ ln(V₂/V₁) when n=1. Work out positive. |
| `steady_flow_heat(mass_flow, h1, h2, work_out=0, v1=0, v2=0, z1=0, z2=0, g=9.80665)` | Q̇ = ṁ[(h₂−h₁)+(v₂²−v₁²)/2+g(z₂−z₁)] + Ẇout |

The polytropic function checks endpoint consistency with PVⁿ = constant (with a log-space tolerance). Lowercase v1/v2 in this function denote total volumes, not velocities. The steady-flow function uses velocities m/s and elevations m. No property tables, phase change model, chemical reaction model or real-gas equation of state are included.

## Fluid mechanics

Density kg/m³, viscosity Pa·s, pressure Pa, velocity m/s, diameter and heads m, flow rate m³/s, power W. Pressure outputs preserve the input pressure datum (absolute or gauge). Default gravity is 9.80665 m/s².

| Function | Formula / model |
|---|---|
| `hydrostatic_pressure(density, depth, surface_pressure=0, g=9.80665)` | P=P₀+ρgh; constant-density static liquid |
| `pipe_area(diameter)` | πD²/4 |
| `volume_flow(area, velocity)` | Q=AV |
| `reynolds_number(density, velocity, diameter, dynamic_viscosity)` | Re=ρabs(V)D/μ |
| `laminar_darcy_factor(reynolds)` | f=64/Re for 0<Re<2300, fully developed circular-pipe flow |
| `darcy_head_loss(friction_factor, length, diameter, velocity, g=9.80665)` | hL=f(L/D)V²/(2g); Darcy factor, not Fanning |
| `minor_head_loss(loss_coefficient, velocity, g=9.80665)` | hL=KV²/(2g) |
| `outlet_pressure(p1, density, v1, v2, z1=0, z2=0, pump_head=0, turbine_head=0, loss_head=0, g=9.80665)` | P₂=P₁+ρ[(v₁²−v₂²)/2+g(z₁−z₂+hP−hT−hL)] |
| `pump_power(density, flow_rate, head, efficiency=1, g=9.80665)` | Input power ρgQh/η |

Extended Bernoulli assumes steady incompressible flow with kinetic-energy correction factors of one and given head additions/losses. It does not predict cavitation or determine turbulent friction factors. Validate all flow assumptions.

## Heat transfer

Heat rates W. Temperature differences must use compatible scales (K and °C differences have the same magnitude). For radiation, temperatures must be absolute K.

| Function | Formula / model |
|---|---|
| `plane_wall_conduction(conductivity, area, thickness, t_hot, t_cold)` | Q̇=kA(T₁−T₂)/L; 1D steady constant conductivity; k W/(m·K) |
| `convection(coefficient, area, surface_temp, fluid_temp)` | Q̇=hA(Ts−Tf); h W/(m²·K) |
| `radiation(emissivity, area, surface_kelvin, surroundings_kelvin)` | Q̇=εσA(Ts⁴−Tsur⁴) with σ=5.670374419×10⁻⁸ W/(m²·K⁴), diffuse gray surface in large isothermal surroundings |

Rates are signed, positive from the first specified side or surface towards the second.

## Unit conversion

`units.convert(value, source, target)` accepts only compatible dimensions. See `units.supported_units()` for the exact, case-sensitive symbols. Examples:

- `convert(10, "kN", "N")` → 10000
- `convert(2, "MPa", "kPa")` → 2000
- `convert(32, "F", "C")` → about 0
- `convert(18, "delta_F", "delta_C")` → 10

Absolute temperature symbols: K, C, F. Temperature-difference symbols: delta_K, delta_C, delta_F. They are intentionally incompatible.

## Further reading

The equations are standard introductory engineering relationships covered in engineering statics, mechanics of materials, thermodynamics, fluid mechanics and heat transfer textbooks. For real designs or safety-sensitive calculations, use authoritative references, verified property data, relevant codes, and independent professional review.
