import subprocess
import sys
import unittest
from pathlib import Path

GENERATOR = Path(__file__).resolve().parents[2] / "dxsamples-4.4.0/scripts/generate_grid.py"


class ModernGridTest(unittest.TestCase):
    def test_python_grid_values(self):
        data = subprocess.check_output([sys.executable, str(GENERATOR)], text=True)
        self.assertIn("gridpositions counts 5 5", data)
        values = data.split("items 25 data follows\n")[1].split("attribute")[0].split()
        self.assertEqual([int(x) for x in values], [i*i + j*j for i in range(5) for j in range(5)])
        self.assertTrue(data.endswith("end\n"))


if __name__ == "__main__":
    unittest.main()
