"""Assemble the lab's initial visual scene in Blender."""

import json
import xml.etree.ElementTree as ET
from functools import lru_cache
from math import pi
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector


# The lab GLBs already use the URDF's Z-up basis. Undo Blender's glTF conversion.
UNDO_GLTF_BASIS = Matrix.Rotation(-pi / 2, 4, "X")


def origin_transform(origin):
    if origin is None:
        return Matrix.Identity(4)

    xyz = tuple(map(float, origin.get("xyz", "0 0 0").split()))
    rpy = tuple(map(float, origin.get("rpy", "0 0 0").split()))
    return Matrix.Translation(xyz) @ Euler(rpy, "XYZ").to_matrix().to_4x4()


def import_mesh(path, placement, scale):
    existing = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    imported = set(bpy.context.scene.objects) - existing
    roots = [obj for obj in imported if obj.parent not in imported]

    if scale == (1.0, 1.0, 1.0):
        for obj in roots:
            obj.matrix_world = placement @ UNDO_GLTF_BASIS @ obj.matrix_world
        return

    # Keep scale above the glTF nodes so their own rotations compose with it.
    visual = bpy.data.objects.new(f"{path.stem} visual transform", None)
    bpy.context.collection.objects.link(visual)
    visual.matrix_world = placement @ Matrix.Diagonal((*scale, 1.0)) @ UNDO_GLTF_BASIS
    for obj in roots:
        obj.parent = visual


def import_urdf_visuals(path, root_pose, joint_values):
    robot = ET.parse(path).getroot()
    joints = {joint.find("child").get("link"): joint for joint in robot.findall("joint")}

    @lru_cache(maxsize=None)
    def link_pose(link_name):
        joint = joints.get(link_name)
        if joint is None:
            return root_pose

        parent = joint.find("parent").get("link")
        placement = origin_transform(joint.find("origin"))
        value = joint_values.get(joint.get("name"), 0)
        joint_type = joint.get("type")
        if value and joint_type in {"prismatic", "revolute", "continuous"}:
            axis_element = joint.find("axis")
            axis_text = axis_element.get("xyz", "1 0 0") if axis_element is not None else "1 0 0"
            axis = Vector(tuple(map(float, axis_text.split()))).normalized()
            if joint_type == "prismatic":
                placement @= Matrix.Translation(axis * value)
            else:
                placement @= Quaternion(axis, value).to_matrix().to_4x4()
        return link_pose(parent) @ placement

    for link in robot.findall("link"):
        for visual in link.findall("visual"):
            mesh = visual.find("geometry/mesh")
            if mesh is None:
                continue
            placement = link_pose(link.get("name")) @ origin_transform(visual.find("origin"))
            scale = tuple(map(float, mesh.get("scale", "1 1 1").split()))
            import_mesh(path.parent / mesh.get("filename"), placement, scale)


def load_lab(folder):
    scene = json.loads((folder / "scene.json").read_text(encoding="utf-8"))
    initial = json.loads((folder / scene["trajectory"]).read_text(encoding="utf-8"))
    room_path = folder / scene["models"][0]["urdf"]
    import_urdf_visuals(room_path, Matrix.Identity(4), initial["frames"][0])

    for obj in scene["objects"]:
        x, y, z, qx, qy, qz, qw = initial["objects"][0][obj["id"]]
        placement = Matrix.Translation((x, y, z))
        placement @= Quaternion((qw, qx, qy, qz)).to_matrix().to_4x4()
        if "urdf" in obj:
            import_urdf_visuals(folder / obj["urdf"], placement, {})
        else:
            import_mesh(folder / obj["mesh"], placement, (1.0, 1.0, 1.0))


if __name__ == "__main__":
    editor = bpy.context.space_data
    if editor and editor.type == "TEXT_EDITOR" and editor.text and editor.text.filepath:
        script_path = bpy.path.abspath(editor.text.filepath)
    else:
        script_path = __file__
    load_lab(Path(script_path).resolve().parent)
