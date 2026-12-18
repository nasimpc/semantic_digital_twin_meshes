"""Run in Blender's Text Editor in an empty scene. Select a joint empty to set its travel."""
import json
import xml.etree.ElementTree as ET
from math import pi
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion


def vector(element, key):
    return tuple(map(float, element.get(key).split()))


def load(folder):
    scene = bpy.context.scene
    visuals = bpy.data.collections.new('Visual Meshes')
    collisions = bpy.data.collections.new('URDF Collisions')
    for collection in (visuals, collisions):
        scene.collection.children.link(collection)
    collisions.hide_render = True
    bpy.context.view_layer.layer_collection.children[collisions.name].hide_viewport = True

    def empty(name, parent=None):
        obj = bpy.data.objects.new(name, None)
        scene.collection.objects.link(obj)
        obj.parent = parent
        obj.empty_display_size = .08
        return obj

    def add(path, name, pose):
        root = empty(name)
        root.location = pose[:3]
        root.rotation_mode = 'QUATERNION'
        root.rotation_quaternion = Quaternion((pose[6], *pose[3:6]))
        robot = ET.parse(path)
        frames = {}
        # The generated trees contain fixed placements and one-axis storage joints.
        for joint in robot.findall('joint'):
            parent = frames.get(joint.find('parent').get('link'), root)
            frame = empty(joint.get('name'), parent)
            frames[joint.find('child').get('link')] = frame
            frame.location = vector(joint.find('origin'), 'xyz')
            frame.rotation_euler = vector(joint.find('origin'), 'rpy')
            if joint.get('type') == 'fixed':
                continue
            axis = vector(joint.find('axis'), 'xyz')
            i = next(i for i, a in enumerate(axis) if a)
            frame['Open'] = 0.0
            frame.id_properties_ui('Open').update(min=0., max=1., description='Fraction of travel')
            slide = joint.get('type') == 'prismatic'
            base = frame.location[i] if slide else 0
            travel = axis[i]*float(joint.find('limit').get('upper'))
            driver = frame.driver_add('location' if slide else 'rotation_euler', i).driver
            var = driver.variables.new()
            var.name = 'fraction'
            var.type = 'SINGLE_PROP'
            var.targets[0].id = frame
            var.targets[0].data_path = '["Open"]'
            driver.expression = f'{base} + ({travel}) * fraction'

        for link in robot.findall('link'):
            parent = frames.get(link.get('name'), root)
            for mesh in link.findall('visual/geometry/mesh'):
                before = set(bpy.data.objects)
                bpy.ops.import_scene.gltf(filepath=str(path.parent / mesh.get('filename')))
                imported = set(bpy.data.objects) - before
                for obj in imported:
                    visuals.objects.link(obj)
                    for collection in list(obj.users_collection):
                        if collection != visuals:
                            collection.objects.unlink(obj)
                    if obj.parent not in imported:
                        # Asset GLBs already use the Z-up URDF basis.
                        matrix = Matrix.Rotation(-pi/2, 4, 'X') @ obj.matrix_world
                        obj.parent = parent
                        obj.matrix_local = matrix
            for shape in link.findall('collision'):
                bm = bmesh.new()
                geom = shape.find('geometry/*')
                if geom.tag == 'box':
                    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*vector(geom, 'size'), 1)))
                elif geom.tag == 'cylinder':
                    radius = float(geom.get('radius'))
                    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=radius,
                                          radius2=radius, depth=float(geom.get('length')))
                else:
                    raise ValueError(geom.tag)
                data = bpy.data.meshes.new(shape.get('name'))
                bm.to_mesh(data)
                bm.free()
                obj = bpy.data.objects.new(shape.get('name'), data)
                collisions.objects.link(obj)
                obj.display_type = 'WIRE'
                obj.parent = parent
                obj.location = vector(shape.find('origin'), 'xyz')
        bpy.context.view_layer.update()

    identity = [0, 0, 0, 0, 0, 0, 1]
    if (folder / 'scene.json').exists():
        layout = json.loads((folder / 'scene.json').read_text())
        add(folder / 'environment.urdf', layout['name'], identity)
        # Keep the shell complete but leave a clear top view in the viewport.
        for obj in visuals.objects:
            if obj.name.startswith('ceiling'):
                obj.hide_set(True)
        for obj in layout['objects']:
            add(folder / obj['urdf'], obj['id'], obj['spawn'])
    else:
        add(folder / 'model.urdf', folder.name, identity)


if __name__ == '__main__':
    script = bpy.context.space_data.text.filepath if bpy.context.area and bpy.context.area.type == 'TEXT_EDITOR' else __file__
    load(Path(bpy.path.abspath(script)).resolve().parent)
