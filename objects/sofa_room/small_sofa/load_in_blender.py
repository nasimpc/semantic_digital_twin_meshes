"""Run in Blender's Text Editor in an empty scene."""
import xml.etree.ElementTree as ET
from math import pi
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix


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

    root = bpy.data.objects.new(folder.name, None)
    scene.collection.objects.link(root)
    root.empty_display_size = .08
    path = folder / 'model.urdf'
    robot = ET.parse(path)

    for link in robot.findall('link'):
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
                    obj.parent = root
                    obj.matrix_local = matrix
        for shape in link.findall('collision'):
            bm = bmesh.new()
            geom, = shape.findall('geometry/*')
            if geom.tag == 'box':
                bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*vector(geom, 'size'), 1)))
            elif geom.tag == 'cylinder':
                radius = float(geom.attrib['radius'])
                bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=radius,
                                      radius2=radius, depth=float(geom.attrib['length']))
            else:
                raise ValueError(geom.tag)
            data = bpy.data.meshes.new(shape.get('name'))
            bm.to_mesh(data)
            bm.free()
            obj = bpy.data.objects.new(shape.get('name'), data)
            collisions.objects.link(obj)
            obj.display_type = 'WIRE'
            obj.parent = root
            origin, = shape.findall('origin')
            obj.location = vector(origin, 'xyz')
            obj.rotation_euler = vector(origin, 'rpy')
    bpy.context.view_layer.update()


if __name__ == '__main__':
    if bpy.context.area and bpy.context.area.type == 'TEXT_EDITOR':
        script = bpy.context.space_data.text.filepath
    else:
        script = __file__
    load(Path(bpy.path.abspath(script)).resolve().parent)
