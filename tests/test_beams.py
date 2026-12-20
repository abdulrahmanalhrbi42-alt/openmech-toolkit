import unittest
from openmech.beams import Beam, PointLoad, UniformLoad


class BeamTests(unittest.TestCase):
    def test_centered_point_load(self):
        b = Beam(6,(PointLoad(3,12000),))
        self.assertEqual(b.reactions.left,6000)
        self.assertEqual(b.reactions.right,6000)
        self.assertEqual(b.moment(3),18000)
        self.assertEqual(b.shear(3,side="left"),6000)
        self.assertEqual(b.shear(3),-6000)
        self.assertEqual(b.moment_extrema()[1].x,3)

    def test_full_span_uniform_load(self):
        b = Beam(8,uniform_loads=(UniformLoad(0,8,3000),))
        self.assertEqual(b.reactions.left,12000)
        self.assertEqual(b.reactions.right,12000)
        self.assertEqual(b.moment(4),24000)
        self.assertEqual(b.shear(4),0)
        self.assertEqual(b.moment_extrema()[1].x,4)

    def test_partial_uniform_load_interior_extremum(self):
        b = Beam(10,uniform_loads=(UniformLoad(2,6,1000),))
        self.assertEqual(b.reactions.left,2400)
        self.assertEqual(b.reactions.right,1600)
        maximum = b.moment_extrema()[1]
        self.assertAlmostEqual(maximum.x,4.4)
        self.assertAlmostEqual(maximum.value,7680)

    def test_combined_loads(self):
        b = Beam(10,(PointLoad(2,5000),),(UniformLoad(4,10,2000),))
        self.assertEqual(b.reactions.left,7600)
        self.assertEqual(b.reactions.right,9400)
        self.assertEqual(b.shear(2,side="left"),7600)
        self.assertEqual(b.shear(2),2600)
        self.assertAlmostEqual(b.moment_extrema()[1].x,5.3)
        self.assertAlmostEqual(b.moment_extrema()[1].value,22090)
        self.assertEqual(b.moment(0),0)
        self.assertEqual(b.moment(10),0)

    def test_overlapping_and_uplift_loads(self):
        b = Beam(6,(PointLoad(4,-3000),),(UniformLoad(0,6,1000),UniformLoad(1,3,2000)))
        self.assertAlmostEqual(b.reactions.left+b.reactions.right,7000)
        self.assertAlmostEqual(b.reactions.right*6,14000)
        for x in (0.5,1.5,2.5,3.5,4.5,5.5):
            h=1e-5
            self.assertAlmostEqual((b.moment(x+h)-b.moment(x-h))/(2*h),b.shear(x),places=4)

    def test_support_load(self):
        b = Beam(4,(PointLoad(0,1000),PointLoad(4,500)))
        self.assertEqual(b.reactions.left,1000)
        self.assertEqual(b.reactions.right,500)
        self.assertEqual(b.shear(2),0)
        self.assertEqual(b.moment(2),0)
        self.assertEqual(b.shear(0,side="left"),0)
        self.assertEqual(b.shear(4,side="right"),0)

    def test_uplift_negative_moment(self):
        b = Beam(2,(PointLoad(1,-2000),))
        self.assertEqual(b.moment_extrema()[0].value,-1000)

    def test_diagram_preserves_jumps_and_extrema(self):
        b = Beam(5,(PointLoad(2,1000),))
        points = b.diagram(4)
        self.assertEqual([p.shear for p in points if p.x==2],[600,-400])
        self.assertEqual(points[0].x,0)
        self.assertEqual(points[-1].x,5)

    def test_no_loads(self):
        b = Beam(3)
        self.assertEqual(b.reactions.left,0)
        self.assertEqual(b.moment_extrema()[1].value,0)

    def test_invalid_inputs(self):
        for factory in (lambda: Beam(0), lambda: Beam(5,(PointLoad(6,1),)),
                        lambda: Beam(5,uniform_loads=(UniformLoad(4,2,1),)),
                        lambda: Beam(5).shear(1,side="invalid"),
                        lambda: Beam(5).moment(-1),lambda: Beam(5).diagram(1),
                        lambda: Beam(float("nan"))):
            with self.subTest(factory=factory), self.assertRaises(ValueError):
                factory()
