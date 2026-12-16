import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "environments" / "aicor_chair"
CHAIR_FOLDER = ROOT / "objects" / "sofa_room" / "chair"


def read_json(name):
    return json.loads((FOLDER / name).read_text(encoding="utf-8"))


def xyz(element, key):
    return tuple(map(float, element.attrib[key].split()))


class ChairTests(unittest.TestCase):
    def setUp(self):
        self.scene = read_json("scene.json")
        self.metadata = read_json(self.scene["semantics"])
        self.chair = self.scene["objects"][0]
        self.robot = ET.parse(FOLDER / self.chair["urdf"]).getroot()
        self.link = self.robot.find("link")

    def test_chair_is_one_independent_body(self):
        self.assertEqual(len(self.robot.findall("link")), 1)
        self.assertIsNone(self.robot.find("joint"))
        self.assertEqual(self.link.get("name"), self.metadata["chair"]["body"])
        mesh = self.link.find("visual/geometry/mesh")
        self.assertEqual(mesh.get("filename"), self.chair["mesh"])
        mass = float(self.link.find("inertial/mass").get("value"))
        self.assertGreater(mass, 0)
        self.assertAlmostEqual(mass, self.metadata["physics"]["massKilograms"])

    def test_standalone_chair_matches_bundled_exports(self):
        mesh = self.link.find("visual/geometry/mesh").get("filename")
        for standalone, bundled in (
            ("model.urdf", self.chair["urdf"]),
            (mesh, self.chair["mesh"]),
            ("semantics.json", self.scene["semantics"]),
            ("rights.json", "rights.json"),
        ):
            with self.subTest(file=standalone):
                self.assertEqual((CHAIR_FOLDER / standalone).read_bytes(),
                                 (FOLDER / bundled).read_bytes())

    def test_initial_pose_places_all_four_glides_on_floor(self):
        first = read_json(self.scene["trajectory"])["objects"][0][self.chair["id"]]
        self.assertEqual(first, self.chair["spawn"])
        self.assertEqual(first[3:], [0, 0, 0, 1])
        room = ET.parse(FOLDER / self.scene["models"][0]["urdf"])
        floor = room.find("link/collision")
        top = xyz(floor.find("origin"), "xyz")[2] + xyz(floor.find("geometry/box"), "size")[2] / 2
        feet = set()
        for shape in self.link.findall("collision"):
            cylinder = shape.find("geometry/cylinder")
            if cylinder is not None:
                x, y, z = xyz(shape.find("origin"), "xyz")
                feet.add((x, y))
                self.assertAlmostEqual(first[2] + z - float(cylinder.get("length")) / 2, top)
        self.assertEqual(len(feet), 4)

    def test_seat_surface_and_open_frame(self):
        seat = self.metadata["chair"]["seat"]
        surface = seat["surface"]
        collision = self.link.find(f"collision[@name='{seat['collision']}']")
        x, y, z = xyz(collision.find("origin"), "xyz")
        w, d, h = xyz(collision.find("geometry/box"), "size")
        self.assertEqual(surface["bounds"], [x - w / 2, x + w / 2, y - d / 2, y + d / 2])
        self.assertAlmostEqual(z + h / 2, surface["height"])
        self.assertAlmostEqual(surface["height"], self.chair["height"])
        # A 30 cm cube should fit between the uprights at mid-height.
        for shape in self.link.findall("collision"):
            box = shape.find("geometry/box")
            if box is None:
                continue
            center = xyz(shape.find("origin"), "xyz")
            sizes = xyz(box, "size")
            gaps = [abs(c - p) - s / 2 for c, p, s in zip(center, (0, 0, 0.25), sizes)]
            self.assertGreaterEqual(max(gaps), 0.15, shape.get("name"))
