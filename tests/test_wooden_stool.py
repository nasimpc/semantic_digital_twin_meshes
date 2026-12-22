"""Inspect the portable stool without the authoring files."""
import json
import math
import os
import struct
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


STOOL = Path(__file__).resolve().parents[1] / 'objects' / 'sofa_room' / 'wooden_stool'
BLENDER = os.environ.get('BLENDER') or shutil.which('blender')


class StoolFinishTests(unittest.TestCase):
    @unittest.skipUnless(BLENDER, 'set BLENDER to exercise the published loader')
    def test_visible_hardware_and_underside_in_standalone_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            path = shutil.copytree(STOOL, Path(temp) / STOOL.name)
            command = [BLENDER, '-b', '--factory-startup', '--python-exit-code', '1',
                       '-P', str(Path(__file__).resolve())]
            run = subprocess.run(command, cwd=path, text=True, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT)
            self.assertEqual(run.returncode, 0, run.stdout[-1200:])

    def setUp(self):
        mesh = ET.parse(STOOL / 'model.urdf').find('link/visual/geometry/mesh')
        with (STOOL / mesh.attrib['filename']).open('rb') as asset:
            asset.seek(12)
            length = int.from_bytes(asset.read(4), 'little')
            self.assertEqual(asset.read(4), b'JSON')
            self.model = json.loads(asset.read(length))
            asset.seek(8, 1)
            self.binary = asset.read()

    def test_exported_normals_are_finite(self):
        for mesh in self.model['meshes']:
            for part in mesh['primitives']:
                normals = self.model['accessors'][part['attributes']['NORMAL']]
                view = self.model['bufferViews'][normals['bufferView']]
                start = view.get('byteOffset', 0) + normals.get('byteOffset', 0)
                for i in range(normals['count']):
                    item = struct.unpack_from('<fff', self.binary, start+i*view.get('byteStride', 12))
                    self.assertTrue(all(map(math.isfinite, item)), (mesh.get('name'), i, item))

    def test_oak_has_separate_embedded_end_and_long_grain_finishes(self):
        model = self.model

        colours = set()
        for mesh in model['meshes']:
            for part in mesh['primitives']:
                material = model['materials'][part['material']]
                pbr = material['pbrMetallicRoughness']
                if 'baseColorTexture' not in pbr:
                    continue
                self.assertIn('TEXCOORD_0', part['attributes'])
                for channel in (pbr['baseColorTexture'], pbr['metallicRoughnessTexture'],
                                material['normalTexture']):
                    source = model['textures'][channel['index']]['source']
                    image = model['images'][source]
                    self.assertIn('bufferView', image)
                    self.assertNotIn('uri', image)
                colours.add(model['textures'][pbr['baseColorTexture']['index']]['source'])
        self.assertGreaterEqual(len(colours), 2)


def inspect_stool():
    import bpy
    import runpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    runpy.run_path('load_in_blender.py', run_name='__main__')
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()

    # The full annotated underside must remain accessible up to the seat.
    def from_below(x, y):
        hit, point, *_ = scene.ray_cast(graph, (x, y, -.01), (0, 0, 1))
        assert hit, (x, y)
        return point.z

    for x in (-.1389, 0, .1389):
        for y in (-.1389, 0, .1389):
            assert abs(from_below(x, y)-.44) < .0001, (x, y)

    # Four glides support the stool. The exposed end grain clears the floor.
    for x in (-.149, .149):
        for y in (-.149, .149):
            assert abs(from_below(x+.006, y)) < .0001, (x, y)
        assert .0005 < from_below(x, 0) < .003, x

    # Each strap wing has two proud fasteners, visible from outside.
    for normal in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)):
        outward = Vector(normal)
        across = Vector((normal[1], normal[0], 0))

        def extent(u):
            start = .20*outward + u*across + Vector((0, 0, .336))
            hit, point, *_ = scene.ray_cast(graph, start, -outward)
            assert hit, (normal, u)
            return point.dot(outward)

        for sign in (-1, 1):
            panel = extent(sign*.05)
            strap = extent(sign*.11)
            assert strap > panel + .0002, (normal, sign, panel, strap)
            for u in (.084, .137):
                head = extent(sign*u)
                assert strap + .0001 < head < .16001, (normal, sign*u, strap, head)


if __name__ == '__main__':
    inspect_stool()
