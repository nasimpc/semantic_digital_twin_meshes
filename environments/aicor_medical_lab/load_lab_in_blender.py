"""Load the medical lab at its first recorded pose with URDF collision overlays."""

import json
import xml.etree.ElementTree as ET
from math import hypot, isfinite, pi
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector


# The lab GLBs already use the URDF's Z-up basis.
UNDO_GLTF_BASIS = Matrix.Rotation(-pi / 2, 4, "X")
COLLISION_GREY = (0.45, 0.45, 0.45, 1)


def origin_transform(origin):
    """Return the link-local transform for an optional URDF origin."""
    if origin is None:
        return Matrix.Identity(4)
    xyz = tuple(map(float, origin.get("xyz", "0 0 0").split()))
    rpy = tuple(map(float, origin.get("rpy", "0 0 0").split()))
    return Matrix.Translation(xyz) @ Euler(rpy, "XYZ").to_matrix().to_4x4()


def joint_transform(urdf, joint, value):
    """Return the child pose relative to its parent link at this joint value."""
    name = joint.attrib["name"]
    kind = joint.get("type")
    if kind not in ("fixed", "prismatic", "revolute", "continuous", "floating"):
        raise ValueError(f"{urdf}: joint {name!r} has unsupported type {kind!r}")

    try:
        origin = origin_transform(joint.find("origin"))
        if kind == "fixed":
            return origin
        if kind == "floating":
            # The rack has no recorded joint pose in this trajectory.
            if value is not None:
                raise ValueError("recorded floating joint poses are unsupported")
            return origin

        axis_element = joint.find("axis")
        xyz = axis_element.get("xyz", "1 0 0") if axis_element is not None else "1 0 0"
        axis = tuple(map(float, xyz.split()))
        length = hypot(*axis)
        if len(axis) != 3 or not isfinite(length) or length == 0:
            raise ValueError("axis must have three finite components and nonzero length")
        direction = Vector(tuple(component / length for component in axis))
        value = 0 if value is None else float(value)
        if not isfinite(value):
            raise ValueError("joint value must be finite")
        if kind == "prismatic":
            motion = Matrix.Translation(value * direction)
        else:
            motion = Matrix.Rotation(value, 4, direction)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{urdf}: joint {name!r}: {error}") from error

    return origin @ motion


def resolve_link_poses(urdf, robot, root_pose, joint_values):
    """Validate the URDF tree and return every link with its world pose."""
    links = {}
    for link in robot.findall("link"):
        name = link.get("name")
        if not name or name in links:
            raise ValueError(f"{urdf}: missing or duplicate link name {name!r}")
        links[name] = link
    if not links:
        raise ValueError(f"{urdf}: URDF contains no links")

    children = {name: [] for name in links}
    parent_joints = {}
    joint_names = set()
    for joint in robot.findall("joint"):
        name = joint.get("name")
        if not name or name in joint_names:
            raise ValueError(f"{urdf}: missing or duplicate joint name {name!r}")
        joint_names.add(name)
        endpoints = []
        for role in ("parent", "child"):
            references = joint.findall(role)
            if len(references) != 1:
                names = [reference.get("link") for reference in references]
                raise ValueError(f"{urdf}: joint {name!r} requires one {role} link, found {names!r}")
            link_name = references[0].get("link")
            if link_name not in links:
                raise ValueError(f"{urdf}: joint {name!r} has unknown {role} link {link_name!r}")
            endpoints.append(link_name)
        parent, child = endpoints
        if child in parent_joints:
            other_joint = parent_joints[child]
            raise ValueError(
                f"{urdf}: link {child!r} has multiple parent joints {other_joint!r} and {name!r}"
            )
        parent_joints[child] = name
        children[parent].append((child, joint_transform(urdf, joint, joint_values.get(name))))

    roots = [name for name in links if name not in parent_joints]
    if not roots:
        raise ValueError(f"{urdf}: no root link due to a cycle among links: {', '.join(links)}")
    if len(roots) > 1:
        raise ValueError(f"{urdf}: multiple root links: {', '.join(roots)}")

    root = roots[0]
    poses = {root: root_pose}
    pending = [root]
    while pending:
        parent = pending.pop()
        for child, transform in children[parent]:
            poses[child] = poses[parent] @ transform
            pending.append(child)
    if len(poses) != len(links):
        unreachable = ", ".join(sorted(links.keys() - poses.keys()))
        raise ValueError(f"{urdf}: cycle in links unreachable from {root!r}: {unreachable}")

    return [(link, poses[name]) for name, link in links.items()]


def import_stl(path):
    """Read the mesh data from a Z-up collision STL."""
    before = set(bpy.data.objects)
    if "stl_import" in dir(bpy.ops.wm):
        bpy.ops.wm.stl_import(filepath=str(path), forward_axis="Y", up_axis="Z")
    else:
        bpy.ops.import_mesh.stl(filepath=str(path), axis_forward="Y", axis_up="Z")
    imported, = set(bpy.data.objects) - before
    mesh = imported.data
    bpy.data.objects.remove(imported, do_unlink=True)
    return mesh


def create_collision_mesh(shape, name):
    """Build a box or cylinder in its local frame."""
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
        return mesh
    finally:
        geometry.free()


def add_collisions(urdf, link, placement, solid, wireframe, material, stl_meshes):
    """Draw a link's primitives and collision meshes at their world poses."""
    for index, collision in enumerate(link.findall("collision"), start=1):
        name = collision.get("name") or f"{link.attrib['name']} collision {index}"
        shape = collision.find("geometry/*")
        transform = placement @ origin_transform(collision.find("origin"))
        if shape.tag == "mesh":
            path = (urdf.parent / shape.attrib["filename"]).resolve()
            if path not in stl_meshes:
                stl_meshes[path] = import_stl(path)
                stl_meshes[path].materials.append(material)
            mesh = stl_meshes[path]
            scale = tuple(map(float, shape.get("scale", "1 1 1").split()))
            transform = transform @ Matrix.Diagonal((*scale, 1))
        else:
            mesh = create_collision_mesh(shape, name)
            mesh.materials.append(material)
        obj = bpy.data.objects.new(name, mesh)
        solid.objects.link(obj)
        obj.matrix_world = transform
        obj.display_type = "SOLID"

        outline = obj.copy()
        outline.name = f"{obj.name} (wireframe)"
        outline.display_type = "WIRE"
        outline.show_in_front = True
        wireframe.objects.link(outline)


def import_visual(urdf, link_name, visual, placement, visuals):
    """Import one mesh visual relative to its link pose."""
    mesh = visual.find("geometry/mesh")
    if mesh is None:
        return
    scale = tuple(map(float, mesh.get("scale", "1 1 1").split()))
    visual_transform = placement @ origin_transform(visual.find("origin")) @ UNDO_GLTF_BASIS

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(urdf.parent / mesh.attrib["filename"]))
    imported = set(bpy.data.objects) - before

    visual_frame = None
    if len(set(scale)) > 1:
        # A parent retains the shear that unequal scale can produce on rotated glTF roots.
        visual_frame = bpy.data.objects.new(f"{link_name} visual transform", None)
        visuals.objects.link(visual_frame)
        visual_frame.matrix_world = visual_transform
        # The glTF basis correction swaps Y and Z when mapping the URDF scale axes.
        sx, sy, sz = scale
        visual_frame.scale = (sx, sz, sy)
    else:
        visual_transform = visual_transform @ Matrix.Diagonal((*scale, 1))

    for obj in imported:
        original_collections = obj.users_collection
        visuals.objects.link(obj)
        for collection in original_collections:
            collection.objects.unlink(obj)
        if obj.parent not in imported:
            if visual_frame is None:
                obj.matrix_world = visual_transform @ obj.matrix_world
            else:
                obj.parent = visual_frame


def load_lab(folder):
    scene = json.loads((folder / "scene.json").read_text(encoding="utf-8"))
    initial = json.loads((folder / scene["trajectory"]).read_text(encoding="utf-8"))
    frames = initial.get("frames", [])
    joint_values = (frames[0] or {}) if frames else {}

    bodies = [(folder / model["urdf"], Matrix.Identity(4), joint_values) for model in scene["models"]]
    for obj in scene["objects"]:
        x, y, z, qx, qy, qz, qw = initial["objects"][0][obj["id"]]
        rotation = Quaternion((qw, qx, qy, qz)).to_matrix().to_4x4()
        bodies.append((folder / obj["urdf"], Matrix.Translation((x, y, z)) @ rotation, {}))

    robots = {}
    posed_bodies = []
    for urdf, root_pose, body_joints in bodies:
        urdf_key = urdf.resolve()
        if urdf_key not in robots:
            try:
                robots[urdf_key] = ET.parse(urdf).getroot()
            except ET.ParseError as error:
                raise ValueError(f"{urdf}: {error}") from error
        links = resolve_link_poses(urdf, robots[urdf_key], root_pose, body_joints)
        posed_bodies.append((urdf, links))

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
    if not collision_material.use_nodes:
        collision_material.use_nodes = True
    shader = collision_material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = COLLISION_GREY

    stl_meshes = {}
    for urdf, links in posed_bodies:
        for link, placement in links:
            for visual in link.findall("visual"):
                import_visual(urdf, link.attrib["name"], visual, placement, visuals)
            add_collisions(urdf, link, placement, solid, wireframe, collision_material, stl_meshes)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    editor = bpy.context.space_data
    if editor and editor.type == "TEXT_EDITOR" and editor.text and editor.text.filepath:
        script_path = bpy.path.abspath(editor.text.filepath)
    else:
        script_path = __file__
    load_lab(Path(script_path).resolve().parent)
