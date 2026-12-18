"""Check the portable sofa-room models without Blender or a simulator."""
import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


OBJECTS = Path(__file__).resolve().parents[1] / 'objects' / 'sofa_room'


def vector(element, key):
    return tuple(map(float, element.attrib[key].split()))


def boxes(link):
    for shape in link.findall('collision'):
        center = vector(shape.find('origin'), 'xyz')
        size = vector(shape.find('geometry/box'), 'size')
        yield shape.get('name'), tuple((x-s/2, x+s/2) for x, s in zip(center, size))


class SofaChecks:
    def setUp(self):
        self.folder = OBJECTS / self.name
        self.robot = ET.parse(self.folder / 'model.urdf')
        self.link = self.robot.find('link')
        self.boxes = dict(boxes(self.link))

    def test_portable_rigid_body_with_measured_dimensions(self):
        self.assertEqual(len(self.robot.findall('link')), 1)
        self.assertIsNone(self.robot.find('joint'))
        self.assertGreater(float(self.link.find('inertial/mass').get('value')), 0)
        inertia = self.link.find('inertial/inertia')
        for axis in ('ixx', 'iyy', 'izz'):
            self.assertGreater(float(inertia.get(axis)), 0)

        mesh = Path(self.link.find('visual/geometry/mesh').get('filename'))
        self.assertFalse(mesh.is_absolute())
        self.assertNotIn('..', mesh.parts)
        with (self.folder / mesh).open('rb') as file:
            self.assertEqual(file.read(4), b'glTF')

        expected = [(-self.width/2, self.width/2), (-.3937, .3937), (0, .7239)]
        for i, (low, high) in enumerate(expected):
            self.assertAlmostEqual(min(box[i][0] for box in self.boxes.values()), low)
            self.assertAlmostEqual(max(box[i][1] for box in self.boxes.values()), high)

    def test_upholstery_connected_to_four_feet_with_open_floor_below(self):
        feet = [box for box in self.boxes.values() if abs(box[2][0]) < 1e-7]
        self.assertEqual(len(feet), 4)
        for x, y, z in self.boxes.values():
            if z[0] < .12:
                self.assertGreater(min(map(abs, x)), self.minimum_foot_offset)
                self.assertLess(x[1] - x[0], .025)

        # A continuous path of touching parts must connect each arm and
        # cushion to the feet, even though all are represented as one link.
        pending = self.boxes.copy()
        connected = [feet[0]]
        while connected:
            current = connected.pop()
            for name, box in list(pending.items()):
                if all(min(b, d) >= max(a, c) - 1e-7
                       for (a, b), (c, d) in zip(current, box)):
                    connected.append(pending.pop(name))
        self.assertFalse(pending, list(pending))

    def test_usable_seat_surfaces_follow_the_sofa(self):
        info = json.loads((self.folder / 'semantics.json').read_text())
        self.assertEqual((info['units'], info['upAxis']), ('metres', 'Z'))
        self.assertEqual(info['dimensions'], [self.width, .7874, .7239])
        self.assertEqual(info['joints'], {})
        surfaces = info['surfaces']
        self.assertEqual(len(surfaces), self.seats)
        self.assertEqual(len({s['collision'] for s in surfaces}), self.seats)
        for surface in surfaces:
            self.assertEqual(surface['frame'], self.link.get('name'))
            self.assertEqual(surface['normal'], [0, 0, 1])
            x0, x1, y0, y1 = surface['bounds']
            z = surface['height']
            seat = self.boxes[surface['collision']]
            self.assertAlmostEqual(z, seat[2][1])
            self.assertTrue(seat[0][0] <= x0 < x1 <= seat[0][1])
            self.assertTrue(seat[1][0] <= y0 < y1 <= seat[1][1])
            self.assertGreater(x1-x0, .45)
            self.assertGreater(y1-y0, .45)
            for x, y, height in self.boxes.values():
                if height[1] > z + 1e-7:
                    self.assertTrue(x[1] <= x0 or x[0] >= x1 or y[1] <= y0 or y[0] >= y1)

    def test_notice_stays_with_the_model(self):
        rights = json.loads((self.folder / 'rights.json').read_text())
        notice = (self.folder / rights['noticeFile']).resolve()
        self.assertTrue(notice.is_relative_to(self.folder))
        self.assertTrue(notice.read_text().strip())

    def test_movable_object_has_mass_in_its_link_frame(self):
        info = json.loads((self.folder / 'semantics.json').read_text())
        self.assertTrue(info['movable'])
        self.assertEqual(info['body'], self.link.get('name'))
        mass = float(self.link.find('inertial/mass').get('value'))
        self.assertAlmostEqual(info['physics']['massKilograms'], mass)
        x, y, z = vector(self.link.find('inertial/origin'), 'xyz')
        self.assertAlmostEqual(x, 0)
        self.assertTrue(-.3937 < y < .3937 and 0 < z < .7239)


class LargeSofaTests(SofaChecks, unittest.TestCase):
    name = 'large_sofa'
    width = 2.04
    minimum_foot_offset = .75
    seats = 3


class SmallSofaTests(SofaChecks, unittest.TestCase):
    name = 'small_sofa'
    width = .9398
    minimum_foot_offset = .25
    seats = 1


class WoodenStoolTests(unittest.TestCase):
    def test_portable_stool_has_open_underside_and_movable_body(self):
        folder = OBJECTS / 'wooden_stool'
        robot = ET.parse(folder / 'model.urdf')
        info = json.loads((folder / 'semantics.json').read_text())
        self.assertEqual(len(robot.findall('link')), 1)
        self.assertIsNone(robot.find('joint'))
        link = robot.find('link')
        collision_boxes = dict(boxes(link))
        for axis, (low, high) in enumerate(((-.16, .16), (-.16, .16), (0, .46))):
            self.assertAlmostEqual(min(b[axis][0] for b in collision_boxes.values()), low)
            self.assertAlmostEqual(max(b[axis][1] for b in collision_boxes.values()), high)

        # A 270 mm square volume must be accessible directly from below.
        for x, y, z in collision_boxes.values():
            self.assertTrue(x[1] <= -.135 or x[0] >= .135 or
                            y[1] <= -.135 or y[0] >= .135 or z[0] >= .43)

        mesh = Path(link.find('visual/geometry/mesh').get('filename'))
        self.assertFalse(mesh.is_absolute())
        self.assertNotIn('..', mesh.parts)
        with (folder / mesh).open('rb') as file:
            self.assertEqual(file.read(4), b'glTF')
        self.assertEqual((info['units'], info['upAxis']), ('metres', 'Z'))
        self.assertEqual(info['dimensions'], [.32, .32, .46])
        self.assertEqual(info['joints'], {})
        self.assertTrue(info['movable'])
        self.assertEqual(info['body'], link.get('name'))
        mass = float(link.find('inertial/mass').get('value'))
        self.assertGreater(mass, 0)
        self.assertAlmostEqual(info['physics']['massKilograms'], mass)
        inertia = link.find('inertial/inertia')
        for axis in ('ixx', 'iyy', 'izz'):
            self.assertGreater(float(inertia.get(axis)), 0)


class FloorLampTests(unittest.TestCase):
    folder = OBJECTS / 'floor_lamp'

    def test_portable_lamp_moves_as_one_body(self) -> None:
        robot = ET.parse(self.folder / 'model.urdf')
        link, = robot.findall('link')
        self.assertIsNone(robot.find('joint'))
        info = json.loads((self.folder / 'semantics.json').read_text())
        self.assertEqual((info['units'], info['upAxis']), ('metres', 'Z'))
        self.assertEqual(info['dimensions'], [.62, .36, 1.94])
        self.assertEqual(info['joints'], {})
        self.assertTrue(info['movable'])
        self.assertEqual(info['body'], link.attrib['name'])

        mass, = link.findall('inertial/mass')
        self.assertGreater(float(mass.attrib['value']), 0)
        self.assertEqual(info['physics']['massKilograms'], float(mass.attrib['value']))
        self.assertTrue(info['physics']['massEstimated'])
        inertia, = link.findall('inertial/inertia')
        for axis in ('ixx', 'iyy', 'izz'):
            self.assertGreater(float(inertia.attrib[axis]), 0)

        visual, = link.findall('visual/geometry/mesh')
        mesh = Path(visual.attrib['filename'])
        self.assertFalse(mesh.is_absolute())
        self.assertTrue((self.folder / mesh).resolve().is_relative_to(self.folder))
        with (self.folder / mesh).open('rb') as file:
            self.assertEqual(file.read(4), b'glTF')

    def test_round_foot_and_two_separate_rods_support_the_uplight(self) -> None:
        robot = ET.parse(self.folder / 'model.urdf')
        bounds = {}
        cylinders = set()
        for shape in robot.findall('link/collision'):
            name = shape.attrib['name']
            center = vector(shape.find('origin'), 'xyz')
            geom, = shape.findall('geometry/*')
            if geom.tag == 'cylinder':
                cylinders.add(name)
                diameter = 2 * float(geom.attrib['radius'])
                size = diameter, diameter, float(geom.attrib['length'])
            else:
                self.assertEqual(geom.tag, 'box')
                size = vector(geom, 'size')
            bounds[name] = [(x-s/2, x+s/2) for x, s in zip(center, size)]

        for i, (low, high) in enumerate(((-.31, .31), (-.18, .18), (0, 1.94))):
            self.assertAlmostEqual(min(b[i][0] for b in bounds.values()), low)
            self.assertAlmostEqual(max(b[i][1] for b in bounds.values()), high)

        self.assertIn('weighted_disc', cylinders)
        column = bounds['column']
        self.assertAlmostEqual(bounds['weighted_disc'][2][1], column[2][0])
        # Both rods should meet the curved head 72 mm below its top.
        head = max(bounds.values(), key=lambda b: b[0][1] - b[0][0])
        self.assertAlmostEqual(head[2][0], 1.868)
        for rod in ('left_rod', 'right_rod'):
            self.assertIn(rod, cylinders)
            x, y, z = bounds[rod]
            self.assertAlmostEqual(z[0], column[2][1])
            self.assertAlmostEqual(z[1], head[2][0])
            self.assertTrue(column[0][0] <= x[0] < x[1] <= column[0][1])
            self.assertTrue(y[0] < 0 < y[1])
        self.assertLess(bounds['left_rod'][0][1], bounds['right_rod'][0][0])
