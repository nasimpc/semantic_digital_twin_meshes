"""Rebuild environments/aicor_sofa_room from the portable furniture and fixtures."""
import shutil
import sys
import xml.etree.ElementTree as ET
from copy import deepcopy
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import room_fixtures as fixtures
from model import OBJECTS, ROOT, dump, numbers


ROOM = ROOT / 'environments' / 'aicor_sofa_room'
DOORS = (2.15, 6.15)
WINDOWS = (1.25, 3.9, 6.6)
# Floor centres and yaw. Local furniture fronts face -Y.
FREE = {
    'large_sofa': [(2.15, 4.15, 0)],
    'small_sofa': [(1.70, 1.95, pi), (2.80, 1.95, pi), (3.90, 3.10, -pi/2)],
    'wooden_stool': [(x, 3.04, 0) for x in (1.50, 2, 2.50, 3)],
    'floor_lamp': [(.33, 4.4, pi/2), (7.67, 4.4, -pi/2)],
    'chair': [(7.63, .55, -pi/2), (7.63, 1.14, -pi/2)],
}


def package(kind):
    source = OBJECTS / kind
    folder = source.relative_to(ROOT)
    target = ROOM / folder
    target.mkdir(parents=True, exist_ok=True)
    for filename in ('README.md', 'rights.json', 'semantics.json', 'model.urdf'):
        shutil.copyfile(source / filename, target / filename)
    # Three levels up now holds the room notice. Keep the chair's link to the repository.
    notice = (source / 'NOTICE.md').read_text()
    (target / 'NOTICE.md').write_text(notice.replace('(../../../NOTICE.md)',
                                                    '(../../../_repository/NOTICE.md)'))
    for pattern in ('assets/*.glb', 'renders/*.png', 'load*_in_blender.py'):
        for path in source.glob(pattern):
            output = target / path.relative_to(source)
            output.parent.mkdir(exist_ok=True)
            shutil.copyfile(path, output)
    return folder


def furniture():
    for kind, poses in FREE.items():
        folder = package(kind)
        urdf = folder / 'model.urdf'
        mesh = ET.parse(ROOM / urdf).find('link/visual/geometry/mesh').get('filename')
        for i, (x, y, yaw) in enumerate(poses, 1):
            name = f'{kind}_{i}'
            yield dict(id=name, key=name, type=kind, urdf=urdf.as_posix(),
                       mesh=(folder / mesh).as_posix(), semantics=(folder / 'semantics.json').as_posix(),
                       spawn=[x, y, 0, 0, 0, sin(yaw/2), cos(yaw/2)], preserveMaterials=True)


def anchor(robot, child, xyz, yaw=0, parent='room'):
    joint = ET.SubElement(robot, 'joint', name=f'place_{child}', type='fixed')
    ET.SubElement(joint, 'parent', link=parent)
    ET.SubElement(joint, 'child', link=child)
    ET.SubElement(joint, 'origin', xyz=numbers(xyz), rpy=numbers((0, 0, yaw)))


def build():
    (ROOM / 'assets').mkdir(parents=True, exist_ok=True)
    (ROOM / '_repository').mkdir(exist_ok=True)
    for filename in ('NOTICE.md', 'LICENSE.txt'):
        shutil.copyfile(ROOT / filename, ROOM / '_repository' / filename)
    robot = ET.Element('robot', name=ROOM.name)
    shell = ET.SubElement(robot, 'link', name='room')
    fixtures.export(ROOM, shell, 'room', fixtures.shell, DOORS, WINDOWS)
    for name, builder, centers, y in (('door', fixtures.door, DOORS, 0),
                                      ('window', fixtures.window, WINDOWS, fixtures.DEPTH)):
        template = ET.Element('link')
        fixtures.export(ROOM, template, name, builder)
        for i, x in enumerate(centers, 1):
            link = deepcopy(template)
            link.set('name', f'{name}_{i}')
            robot.append(link)
            anchor(robot, link.get('name'), (x, y, 0))
    wall = ET.SubElement(robot, 'link', name='wall_screen')
    fixtures.export(ROOM, wall, 'wall_screen', fixtures.wall_screen)
    anchor(robot, 'wall_screen', (0, 2.95, 1.27), pi/2)

    storage = []
    for kind, x, y in (('shelving_divider', 5.57, 3.30), ('tv_console', 7.75, 2.81)):
        folder = package(kind)
        source = ET.parse(ROOT / folder / 'model.urdf').getroot()
        for mesh in source.iter('mesh'):
            mesh.set('filename', (folder / mesh.get('filename')).as_posix())
        anchor(robot, kind, (x, y, 0), -pi/2)
        robot.extend(source)
        storage.append(dict(body=kind, semantics=(folder / 'semantics.json').as_posix()))
    tv = ET.SubElement(robot, 'link', name='tv_screen')
    fixtures.export(ROOM, tv, 'tv_screen', fixtures.tv_screen)
    anchor(robot, 'tv_screen', (0, .03, .60), parent='tv_console')

    ET.indent(robot, space='  ')
    ET.ElementTree(robot).write(ROOM / 'environment.urdf', encoding='utf-8', xml_declaration=True)
    joints = [j.get('name') for j in robot.findall('joint') if j.get('type') != 'fixed']
    objects = list(furniture())
    model = dict(name=ROOM.name, urdf='environment.urdf', prefix='', robot=False,
                 links=len(robot.findall('link')), movableJoints=joints, preserveMaterials=True)
    dump(ROOM / 'trajectory.json', dict(framesPerSecond=1, frames=[dict.fromkeys(joints, 0)],
                                        objects=[{o['id']: o['spawn'] for o in objects}]))
    dump(ROOM / 'scene.json', dict(name=ROOM.name, environmentName='AICOR sofa room',
                                   units='metres', upAxis='Z', framesPerSecond=1,
                                   trajectory='trajectory.json', models=[model], objects=objects,
                                   storage=storage, camera=dict(position=[5.39, .68, 1.48],
                                                                target=[2.1, 3.24, .86])))
    shutil.copyfile(OBJECTS / 'shelving_divider' / 'load_in_blender.py', ROOM / 'load_in_blender.py')


if __name__ == '__main__':
    build()
