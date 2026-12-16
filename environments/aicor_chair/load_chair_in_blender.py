"""Load the floor and chair at their initial poses with a collision overlay."""

import json
import xml.etree.ElementTree as ET
from math import pi
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion


# Like the lab, these meshes already use URDF coordinates (metres, Z up).
UNDO_GLTF_BASIS = Matrix.Rotation(-pi / 2, 4, "X")
COLLISION_GREY = (0.45, 0.45, 0.45, 1)


def add_collisions(link, placement, solid, wireframe, material):
    """Draw the URDF collision primitives in the body's frame."""
    for index, collision in enumerate(link.findall("collision"), start=1):
        name = collision.get("name") or f"{link.attrib['name']} collision {index}"
        origin = collision.find("origin")
        xyz = origin.get("xyz", "0 0 0") if origin is not None else "0 0 0"
        rpy = origin.get("rpy", "0 0 0") if origin is not None else "0 0 0"
        translation = Matrix.Translation(tuple(map(float, xyz.split())))
        rotation = Euler(tuple(map(float, rpy.split())), "XYZ").to_matrix().to_4x4()

        shape = collision.find("geometry/*")
        geometry = bmesh.new()
        try:
            if shape.tag == "box":
                size = tuple(map(float, shape.attrib["size"].split()))
                bmesh.ops.create_cube(geometry, size=1, matrix=Matrix.Diagonal((*size, 1)))
            elif shape.tag == "cylinder":
                radius = float(shape.attrib["radius"])
                bmesh.ops.create_cone(
                    geometry, cap_ends=True, segments=64, radius1=radius,
                    radius2=radius, depth=float(shape.attrib["length"]),
                )
            else:
                raise ValueError(f"Unsupported collision geometry for {name}: {shape.tag}")
            mesh = bpy.data.meshes.new(name)
            geometry.to_mesh(mesh)
        finally:
            geometry.free()

        mesh.materials.append(material)
        obj = bpy.data.objects.new(name, mesh)
        solid.objects.link(obj)
        obj.matrix_world = placement @ translation @ rotation
        obj.display_type = "SOLID"

        outline = obj.copy()
        outline.name = f"{name} (wireframe)"
        outline.display_type = "WIRE"
        outline.show_in_front = True
        wireframe.objects.link(outline)


def import_body(urdf, placement, visuals, solid, wireframe, material):
    """Each rigid body has a single mesh at the link origin."""
    link = ET.parse(urdf).find("link")
    mesh = link.find("visual/geometry/mesh")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(urdf.parent / mesh.attrib["filename"]))
    imported = set(bpy.data.objects) - before
    for obj in imported:
        original_collections = obj.users_collection
        visuals.objects.link(obj)
        for collection in original_collections:
            collection.objects.unlink(obj)
        if obj.parent not in imported:
            obj.matrix_world = placement @ UNDO_GLTF_BASIS @ obj.matrix_world
    add_collisions(link, placement, solid, wireframe, material)


def load_chair(folder):
    scene = json.loads((folder / "scene.json").read_text(encoding="utf-8"))
    initial = json.loads((folder / scene["trajectory"]).read_text(encoding="utf-8"))
    blender_scene = bpy.context.scene
    visuals = bpy.data.collections.new("Visual Meshes")
    blender_scene.collection.children.link(visuals)
    collisions = bpy.data.collections.new("URDF Collisions")
    blender_scene.collection.children.link(collisions)
    collisions.hide_render = True
    solid = bpy.data.collections.new("Solid Colliders")
    wireframe = bpy.data.collections.new("Wireframe Colliders")
    collisions.children.link(solid)
    collisions.children.link(wireframe)
    for view_layer in blender_scene.view_layers:
        collision_layer = view_layer.layer_collection.children[collisions.name]
        collision_layer.hide_viewport = True
        collision_layer.children[wireframe.name].hide_viewport = True

    collision_material = bpy.data.materials.new("Collision Grey")
    collision_material.diffuse_color = COLLISION_GREY
    collision_material.use_nodes = True
    shader = collision_material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = COLLISION_GREY

    for model in scene["models"]:
        import_body(
            folder / model["urdf"], Matrix.Identity(4), visuals, solid, wireframe, collision_material
        )
    for obj in scene["objects"]:
        x, y, z, qx, qy, qz, qw = initial["objects"][0][obj["id"]]
        rotation = Quaternion((qw, qx, qy, qz)).to_matrix().to_4x4()
        placement = Matrix.Translation((x, y, z)) @ rotation
        import_body(folder / obj["urdf"], placement, visuals, solid, wireframe, collision_material)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    editor = bpy.context.space_data
    if editor and editor.type == "TEXT_EDITOR" and editor.text and editor.text.filepath:
        script_path = bpy.path.abspath(editor.text.filepath)
    else:
        script_path = __file__
    load_chair(Path(script_path).resolve().parent)
