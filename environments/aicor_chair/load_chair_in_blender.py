"""Add the floor and movable chair at their initial poses to a Blender scene."""

import json
import xml.etree.ElementTree as ET
from math import pi
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion


# Like the lab, these meshes already use URDF coordinates (metres, Z up).
UNDO_GLTF_BASIS = Matrix.Rotation(-pi / 2, 4, "X")


def import_body(urdf, placement):
    """Each rigid body has a single mesh at the link origin."""
    mesh = ET.parse(urdf).find("link/visual/geometry/mesh")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(urdf.parent / mesh.attrib["filename"]))
    imported = set(bpy.data.objects) - before
    for obj in imported:
        if obj.parent not in imported:
            obj.matrix_world = placement @ UNDO_GLTF_BASIS @ obj.matrix_world


def load_chair(folder):
    scene = json.loads((folder / "scene.json").read_text(encoding="utf-8"))
    initial = json.loads((folder / scene["trajectory"]).read_text(encoding="utf-8"))
    for model in scene["models"]:
        import_body(folder / model["urdf"], Matrix.Identity(4))
    for obj in scene["objects"]:
        x, y, z, qx, qy, qz, qw = initial["objects"][0][obj["id"]]
        rotation = Quaternion((qw, qx, qy, qz)).to_matrix().to_4x4()
        import_body(folder / obj["urdf"], Matrix.Translation((x, y, z)) @ rotation)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    editor = bpy.context.space_data
    if editor and editor.type == "TEXT_EDITOR" and editor.text and editor.text.filepath:
        script_path = bpy.path.abspath(editor.text.filepath)
    else:
        script_path = __file__
    load_chair(Path(script_path).resolve().parent)
