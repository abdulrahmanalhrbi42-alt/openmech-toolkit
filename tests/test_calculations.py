import math
import unittest
from openmech import fluids, heat, materials, thermo, units


class UnitTests(unittest.TestCase):
    def test_pressure(self):
        self.assertAlmostEqual(units.convert(2,"MPa","kPa"),2000)
        self.assertAlmostEqual(units.convert(1,"psi","Pa"),6894.757293168)

    def test_mixed_units(self):
        self.assertEqual(units.convert(1,"in","mm"),25.4)
        self.assertAlmostEqual(units.convert(60,"L/min","L/s"),1)

    def test_absolute_temperatures(self):
        self.assertAlmostEqual(units.convert(32,"F","K"),273.15)
        self.assertAlmostEqual(units.convert(100,"C","F"),212)
        self.assertAlmostEqual(units.convert(-459.67,"F","K"),0)

    def test_temperature_intervals(self):
        self.assertAlmostEqual(units.convert(18,"delta_F","delta_C"),10)

    def test_invalid_units(self):
        for args in ((1,"m","kg"),(1,"xx","m"),(-1,"K","C"),(1,"C","delta_K")):
            with self.subTest(args=args),self.assertRaises(ValueError):
                units.convert(*args)


class MaterialTests(unittest.TestCase):
    def test_rectangle(self):
        s = materials.rectangle(.1,.2)
        self.assertAlmostEqual(s.area,.02)
        self.assertAlmostEqual(s.inertia,.1*.2**3/12)
        self.assertAlmostEqual(s.section_modulus,.1*.2**2/6)

    def test_circle_annulus(self):
        self.assertAlmostEqual(materials.circle(.05).inertia,math.pi*.05**4/64)
        s = materials.hollow_circle(.05,.03)
        self.assertAlmostEqual(s.area,math.pi*(.05**2-.03**2)/4)

    def test_axial_and_bending_stress(self):
        self.assertEqual(materials.axial_stress(1000,.001),1e6)
        self.assertAlmostEqual(materials.bending_stress(100,.05,1e-6),-5e6)

    def test_torsion_and_deformation(self):
        self.assertAlmostEqual(materials.torsional_shear(50,.02,2e-7),5e6)
        self.assertAlmostEqual(materials.axial_deformation(1000,2,.001,200e9),1e-5)

    def test_von_mises(self):
        self.assertEqual(materials.von_mises_plane_stress(100,0,0),100)
        self.assertAlmostEqual(materials.von_mises_plane_stress(0,0,100),math.sqrt(3)*100)

    def test_invalid_geometry(self):
        for args in ((.03,.05),(.05,.05)):
            with self.assertRaises(ValueError):
                materials.hollow_circle(*args)
        with self.assertRaises(ValueError):
            materials.axial_stress(1,0)


class ThermoTests(unittest.TestCase):
    def test_closed_system(self):
        self.assertEqual(thermo.closed_system_energy(500,100,20,50),370)
        self.assertEqual(thermo.closed_system_energy(500,100,20,50,delta_ke=10,delta_pe=-5),365)

    def test_ideal_gas(self):
        p=thermo.ideal_gas_pressure(1,287,300,.861)
        self.assertAlmostEqual(p,100000)
        self.assertAlmostEqual(thermo.ideal_gas_temperature(p,.861,1,287),300)
        self.assertAlmostEqual(thermo.ideal_gas_volume(1,287,300,p),.861)

    def test_isothermal_boundary_work(self):
        self.assertAlmostEqual(thermo.polytropic_work(100000,1,50000,2,1),100000*math.log(2))

    def test_polytropic_expansion_and_compression(self):
        n=1.3
        p2=200000/2**n
        work=(p2*2-200000)/(1-n)
        self.assertAlmostEqual(thermo.polytropic_work(200000,1,p2,2,n),work)
        self.assertAlmostEqual(thermo.polytropic_work(p2,2,200000,1,n),-work)

    def test_near_isothermal(self):
        n=1+1e-12
        self.assertAlmostEqual(thermo.polytropic_work(1,1,2**(-n),2,n),math.log(2),places=9)

    def test_steady_flow(self):
        self.assertEqual(thermo.steady_flow_heat(2,100000,120000,work_out=10000),50000)
        self.assertEqual(thermo.steady_flow_heat(1,100,100,v1=0,v2=10),50)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            thermo.ideal_gas_pressure(1,287,-1,1)
        with self.assertRaises(ValueError):
            thermo.polytropic_work(100000,1,100000,2,1)
        with self.assertRaises(ValueError):
            thermo.closed_system_energy(-1,0,0,0)


class FluidTests(unittest.TestCase):
    def test_hydrostatic(self):
        self.assertAlmostEqual(fluids.hydrostatic_pressure(1000,5,g=9.81),49050)

    def test_flow(self):
        self.assertAlmostEqual(fluids.volume_flow(fluids.pipe_area(.1),2),math.pi*.1**2/2)

    def test_reynolds_and_friction(self):
        re=fluids.reynolds_number(1000,.1,.01,.001)
        self.assertAlmostEqual(re,1000)
        self.assertAlmostEqual(fluids.laminar_darcy_factor(re),.064)
        with self.assertRaises(ValueError):
            fluids.laminar_darcy_factor(4000)

    def test_head_losses(self):
        self.assertAlmostEqual(fluids.darcy_head_loss(.02,10,.1,3,g=9.81),.02*100*9/19.62)
        self.assertAlmostEqual(fluids.minor_head_loss(2,3,g=9.81),18/19.62)

    def test_bernoulli_with_head(self):
        p2=fluids.outlet_pressure(100000,1000,1,2,z1=3,z2=1,pump_head=5,loss_head=2,g=9.81)
        self.assertAlmostEqual(p2,147550)

    def test_pump_power(self):
        self.assertAlmostEqual(fluids.pump_power(1000,.01,20,efficiency=.8,g=9.81),2452.5)
        with self.assertRaises(ValueError):
            fluids.pump_power(1000,.01,20,efficiency=1.1)


class HeatTests(unittest.TestCase):
    def test_conduction(self):
        self.assertEqual(heat.plane_wall_conduction(.5,10,.1,30,20),500)
        self.assertEqual(heat.plane_wall_conduction(.5,10,.1,20,30),-500)

    def test_convection(self):
        self.assertEqual(heat.convection(10,2,60,20),800)

    def test_radiation(self):
        self.assertEqual(heat.radiation(.9,1,300,300),0)
        self.assertAlmostEqual(heat.radiation(1,1,400,300),5.670374419e-8*(400**4-300**4))
        with self.assertRaises(ValueError):
            heat.radiation(2,1,400,300)
