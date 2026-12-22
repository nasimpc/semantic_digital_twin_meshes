"""Public room finishes in the portable environment."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


ROOM = Path(__file__).resolve().parents[1] / 'environments' / 'aicor_sofa_room'
BLENDER = os.environ.get('BLENDER') or shutil.which('blender')


class RoomShellTests(unittest.TestCase):
    def test_floor_wall_and_skirting_have_portable_surface_detail(self):
        model, = json.loads((ROOM / 'scene.json').read_text())['models']
        shell = ET.parse(ROOM / model['urdf']).find("link[@name='room']")
        data = (ROOM / shell.find('visual/geometry/mesh').get('filename')).read_bytes()
        length = int.from_bytes(data[12:16], 'little')
        gltf = json.loads(data[20:20+length])

        # Identify the exposed finishes by their location in the envelope.
        found = set()
        for node in gltf['nodes']:
            z = node.get('translation', [0, 0, 0])[2]
            for part in gltf['meshes'][node['mesh']]['primitives']:
                attrs = part['attributes']
                points = gltf['accessors'][attrs['POSITION']]
                width, depth, height = (b-a for a, b in zip(points['min'], points['max']))
                top = z + points['max'][2]
                if width > 7.99 and abs(top) < .0001:
                    surface = 'floor'
                elif height > 2.99:
                    surface = 'wall'
                elif depth > 4.9 and .06 < height <= .091 and top > .06:
                    surface = 'skirting'
                else:
                    continue
                found.add(surface)
                material = gltf['materials'][part['material']]
                pbr = material['pbrMetallicRoughness']
                self.assertIn('TEXCOORD_0', attrs, surface)
                for slot in (pbr.get('baseColorTexture'), material.get('normalTexture'),
                             pbr.get('metallicRoughnessTexture')):
                    self.assertIsNotNone(slot, surface)
                    texture = gltf['textures'][slot['index']]
                    image = gltf['images'][texture['source']]
                    self.assertIn('bufferView', image, surface)
                    self.assertNotIn('uri', image, surface)
        self.assertEqual(found, {'floor', 'wall', 'skirting'})

    @unittest.skipUnless(BLENDER, 'set BLENDER to exercise the published loader')
    def test_sockets_and_floor_junction_in_standalone_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            path = shutil.copytree(ROOM, Path(temp) / ROOM.name)
            command = [BLENDER, '-b', '--factory-startup', '--python-exit-code', '1',
                       '-P', str(Path(__file__).resolve())]
            run = subprocess.run(command, cwd=path, text=True, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT)
            self.assertEqual(run.returncode, 0, run.stdout[-12000:])


def inspect_shell():
    import bpy
    import runpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    runpy.run_path('load_in_blender.py', run_name='__main__')
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()

    # Rays from inside the room. Distances are measured out from the wall.
    for wall, sign, y, sockets in ((0, 1, 2.95, (.125, .175, .225)),
                                   (8, -1, 4.125, (.255,))):
        def surface(across, height):
            hit, point, *_ = scene.ray_cast(graph, (wall+sign*.1, y+across, height),
                                           (-sign, 0, 0))
            assert hit, (wall, across, height)
            return sign*(point.x-wall)

        for z in sockets:
            rim = surface(.022, z)
            recess = surface(.005, z)
            assert .009 < rim < .05 and 0 < recess < rim-.005, (wall, z, rim, recess)
            for pin in (-.0095, .0095):
                assert surface(pin, z) < recess-.001, (wall, z, pin)

        assert abs(surface(.07, .16)) < .0001
        for z in (.001, .045, .081):
            assert abs(surface(.07, z)-.014) < .001
        hit, point, *_ = scene.ray_cast(graph, (wall+sign*.015, y+.07, .06), (0, 0, -1))
        assert hit and abs(point.z) < .0001, (wall, point)

    # All three sills have skirting below the projecting granite lip.
    for x in (1.25, 3.9, 6.6):
        def front(z):
            hit, point, *_ = scene.ray_cast(graph, (x, 4.84, z), (0, 1, 0))
            assert hit, (x, z)
            return point.y

        assert 4.8599 <= front(.13) < front(.045) < front(.1) < 4.95, x


if __name__ == '__main__':
    inspect_shell()
