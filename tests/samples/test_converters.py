import os
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[2] / "dxsamples"


class ConverterTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def build(self, rel):
        source = SAMPLES / "util" / rel
        exe = self.root / source.stem
        subprocess.run(
            [os.environ.get("CC", "cc"), "-std=gnu11", "-Wno-implicit-int",
             str(source), "-o", str(exe), "-lm"], check=True,
        )
        return exe

    def test_fluent_small_curvilinear_grid(self):
        exe = self.build("fluent/Fluent2DX.c")
        src = self.root / "tiny.unv"
        src.write_text(
            "GRID SIZE\n3 3 1 0\nCURVILINEAR\n0 1 0 1\n0 0 1 1\n"
            "CELL TYPES\n1 1 1 1 1 1 1 1 1\nSTATIC PRESSURE\n10 20 30 40\n"
            "U-VELOCITY\n1 2 3 4\nV-VELOCITY\n5 6 7 8\n"
        )
        out = subprocess.check_output([str(exe), str(src)], text=True, timeout=10)
        self.assertIn('class gridconnections counts 2 2', out)
        pressure = out.split('pressurearray" class array type float rank 0 items 4 data follows\n')[1]
        self.assertEqual([float(x) for x in pressure.split("Object")[0].split()], [10, 30, 20, 40])
        self.assertIn('member "velocity" value "velocityfield"', out)
        self.assertNotEqual(subprocess.run([str(exe)], capture_output=True).returncode, 0)

    def test_fluent_three_component_velocity(self):
        exe = self.build("fluent/Fluent2DX.c")
        src = self.root / "velocity.unv"
        src.write_text(
            "GRID SIZE\n3 3 3 0\n"
            "U-VELOCITY\n1 1 1 1 1 1 1 1\n"
            "V-VELOCITY\n2 2 2 2 2 2 2 2\n"
            "W-VELOCITY\n3 3 3 3 3 3 3 3\n"
        )
        out = subprocess.check_output([str(exe), str(src)], text=True, timeout=10)
        values = out.split(
            'velocityarray" class array type float rank 1 shape 3 items 8 data follows\n'
        )[1].split("Object")[0]
        self.assertEqual([float(value) for value in values.split()], [1, 2, 3] * 8)

    def test_native_plot3d_ascii_conversion(self):
        exe = self.build("plot3d/Plot3DtoDX.c")
        xyz, q = self.root / "tiny.xyz", self.root / "tiny.q"
        xyz.write_bytes(struct.pack("=2i8f", 2, 2, 0, 1, 0, 1, 0, 0, 1, 1))
        q.write_bytes(struct.pack("=2i20f", 2, 2, 0.1, 0, 1, 0, *range(1, 17)))
        out = subprocess.check_output(
            [str(exe), "-xyz", str(xyz), "-q", str(q), "-dim", "2", "-ascii"],
            text=True, timeout=10,
        )
        self.assertIn('class gridconnections counts 2 2', out)
        density = out.split('densityarray0" class array type float rank 0 items 4 ascii data follows\n')[1]
        self.assertEqual([float(x) for x in density.split("object")[0].split()], [1, 3, 2, 4])
        self.assertNotEqual(subprocess.run([str(exe), "-xyz"], capture_output=True).returncode, 0)

    def test_native_plot3d_ascii_conversion_with_iblank(self):
        exe = self.build("plot3d/Plot3DtoDX.c")
        xyz, q = self.root / "tiny.xyz", self.root / "tiny.q"
        xyz.write_bytes(
            struct.pack("=2i8f4i", 2, 2, 0, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 1)
        )
        q.write_bytes(struct.pack("=2i20f", 2, 2, 0.1, 0, 1, 0, *range(1, 17)))
        out = subprocess.check_output(
            [str(exe), "-xyz", str(xyz), "-q", str(q), "-dim", "2", "-ascii", "-iblank"],
            text=True, timeout=10,
        )
        invalid = out.split('invalidarray0" class array type int items 4 ascii data follows\n')[1]
        self.assertEqual([int(x) for x in invalid.split("attribute")[0].split()], [1, 1, 0, 1])
        self.assertIn('component "iblank positions" "invalidarray0"', out)

    def test_pic_without_notes(self):
        exe = self.build("biorad-pic/PIC2dx.c")
        src = self.root / "tiny.pic"
        header = bytearray(76)
        struct.pack_into("<3H", header, 0, 2, 2, 2)
        struct.pack_into("<H", header, 14, 1)  # 8-bit samples
        struct.pack_into("<H", header, 54, 12345)
        header[18:22] = b"tiny"
        src.write_bytes(header + bytes(range(8)))
        out = subprocess.check_output([str(exe), "-i", str(src)], text=True, timeout=10)
        self.assertIn("gridpositions counts 2 2 2", out)
        self.assertIn("type unsigned char rank 0 items 8 lsb ieee", out)
        self.assertIn(f"data file {src},76", out)
        self.assertNotEqual(subprocess.run([str(exe)], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
