import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree


class CLITests(unittest.TestCase):
    def call(self,*args):
        return subprocess.run([sys.executable,"-m","openmech",*args],capture_output=True,text=True)

    def test_version(self):
        self.assertEqual(self.call("--version").stdout.strip(),"0.1.0")

    def test_cli_stress(self):
        run=self.call("stress","1000","0.001")
        self.assertEqual(run.returncode,0,run.stderr)
        self.assertEqual(json.loads(run.stdout),{"value":1000000,"unit":"Pa"})

    def test_other_commands(self):
        cases=[
            (("convert","2","MPa","kPa"),2000,"kPa"),
            (("ideal-gas","1","287","300","0.861"),100000,"Pa"),
            (("reynolds","1000","0.1","0.01","0.001"),1000,"dimensionless"),
            (("conduction","0.5","10","0.1","30","20"),500,"W"),
        ]
        for command, expected, unit in cases:
            with self.subTest(command=command):
                run=self.call(*command)
                self.assertEqual(run.returncode,0,run.stderr)
                result=json.loads(run.stdout)
                self.assertAlmostEqual(result["value"],expected)
                self.assertEqual(result["unit"],unit)

    def test_cli_validation(self):
        run=self.call("stress","1000","0")
        self.assertEqual(run.returncode,2)
        self.assertIn("area must be positive",run.stderr)

    def test_beam_exports(self):
        with tempfile.TemporaryDirectory() as directory:
            csv_path=Path(directory)/"beam.csv"
            svg_path=Path(directory)/"beam.svg"
            run=self.call("beam","--length","6","--point","3","12000","--csv",str(csv_path),"--svg",str(svg_path))
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(run.stdout)["maximum_moment"]["value_Nm"],18000)
            with csv_path.open() as f:
                rows=list(csv.DictReader(f))
            self.assertTrue(any(float(row["x_m"])==3 and float(row["shear_N"])==-6000 for row in rows))
            root=ElementTree.parse(svg_path).getroot()
            self.assertTrue(root.tag.endswith("svg"))
