"""Generate link-local, Z-up GLBs and corresponding fixed collision boxes."""
import xml.etree.ElementTree as ET

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

from model import clear, numbers, origin


# Clear interior dimensions in metres.
WIDTH, DEPTH, HEIGHT = 8, 4.95, 3
WALL_THICKNESS = .10
DOOR_WIDTH, DOOR_HEIGHT = .90, 2.10
WINDOW_WIDTH = 2


def finish(name, rgb, rough=.6, metal=0, texture=None):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    shader = material.node_tree.nodes.get('Principled BSDF')
    color = np.array(list(bytes.fromhex(rgb))) / 255.
    material.diffuse_color = (*color**2.2, 1)
    shader.inputs['Base Color'].default_value = material.diffuse_color
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    if texture is not None:
        h, w = texture.shape
        image = bpy.data.images.new(name, w, h, alpha=False)
        pixels = np.ones((h, w, 4), dtype=np.float32)
        pixels[:, :, :3] = np.clip(color * texture[:, :, None], 0, 1)
        image.pixels.foreach_set(pixels.ravel())
        image.pack()
        node = material.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = image
        material.node_tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])


def box(name, material, center, size, bevel=.002, link=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1)))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.materials.append(bpy.data.materials[material])
    if material in ('carpet', 'oak'):
        uv = mesh.uv_layers.new()
        # Dots repeat every 65 mm. The oak grain runs vertically on the doors.
        axes, scale = ((0, 1), .52) if material == 'carpet' else ((0, 2), 1)
        for loop in mesh.loops:
            p = mesh.vertices[loop.vertex_index].co
            uv.data[loop.index].uv = tuple((p[i]+center[i])/scale for i in axes)
    part = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(part)
    part.location = center
    if bevel:
        if hasattr(mesh, 'use_auto_smooth'):  # Blender 3.6
            mesh.use_auto_smooth = True
        edge = part.modifiers.new('Edge radius', 'BEVEL')
        edge.width, edge.segments = min(bevel, min(size)*.4), 3
        edge.harden_normals = True
        part.modifiers.new('Face normals', 'WEIGHTED_NORMAL')
    if link is not None:
        collision(link, name, center, size)


def collision(link, name, center, size):
    if link.find(f"collision[@name='{name}']") is not None:
        name += f"_{len(link.findall('collision'))}"
    shape = ET.SubElement(link, 'collision', name=name)
    origin(shape, center)
    ET.SubElement(ET.SubElement(shape, 'geometry'), 'box', size=numbers(size))


def shell(link, doors, windows):
    y, x = np.indices((512, 512))
    pile = np.random.default_rng(42).normal(1., .07, x.shape)
    pile[np.hypot(x % 64 - 32, y % 64 - 32) < 2] = 2.4
    finish('carpet', '696868', .93, texture=pile)
    finish('paint', 'f4f1e8')
    finish('trim', '383637')
    half_wall = WALL_THICKNESS/2
    slab = (WIDTH, DEPTH, WALL_THICKNESS)
    box('floor', 'carpet', (WIDTH/2, DEPTH/2, -half_wall), slab, 0, link)
    box('ceiling', 'paint', (WIDTH/2, DEPTH/2, HEIGHT+half_wall), slab, 0, link)
    for side, sign in ((0, 1), (WIDTH, -1)):
        box('end_wall', 'paint', (side-half_wall*sign, DEPTH/2, HEIGHT/2),
            (WALL_THICKNESS, DEPTH, HEIGHT), 0, link)
        box('skirting', 'trim', (side+.007*sign, DEPTH/2, .045), (.014, DEPTH, .09), link=link)
    for centers, radius, wall_y in ((doors, DOOR_WIDTH/2, -half_wall),
                                   (windows, WINDOW_WIDTH/2, DEPTH+half_wall)):
        for start, end in zip([0] + [x+radius for x in centers], [x-radius for x in centers] + [WIDTH]):
            x = (start+end)/2
            box('pier', 'paint', (x, wall_y, HEIGHT/2), (end-start, WALL_THICKNESS, HEIGHT), 0, link)
            if centers == doors:
                box('skirting', 'trim', (x, .007, .045), (end-start, .014, .09), link=link)
    for x in doors:
        box('lintel', 'paint', (x, -half_wall, (HEIGHT+DOOR_HEIGHT)/2),
            (DOOR_WIDTH, WALL_THICKNESS, HEIGHT-DOOR_HEIGHT), 0, link)
    box('service_wall', 'paint', (3.45, .09, HEIGHT/2), (1.35, .18, HEIGHT), .002, link)
    box('skirting', 'trim', (3.45, .187, .045), (1.35, .014, .09), link=link)
    for x in (.47, 1.15, 2, 3.45, 4.93, 5.96, 6.72, 7.54):
        depth = .18 if x == 3.45 else 0
        box('air_return', 'paint', (x, depth+.006, 2.54), (.50, .012, .13))
        for z in (2.505, 2.54, 2.575):
            box('vent', 'trim', (x, depth+.013, z), (.474, .002, .013))


def door(link):
    y, x = np.indices((512, 512))
    grain = x + 2.5*np.sin(y*np.pi/256 + x/20) + np.sin(y*np.pi/128 + x/13)
    finish('oak', 'c28d55', texture=1 + .03*np.sin(grain*2) + .022*np.cos(grain*.6))
    finish('steel', 'c2c2bf', .3, .7)
    finish('frosted', '777269', .39)
    box('jamb', 'steel', (0, -WALL_THICKNESS/2, DOOR_HEIGHT/2),
        (DOOR_WIDTH, WALL_THICKNESS, DOOR_HEIGHT), link=link)
    box('door_leaf', 'oak', (0, .006, 1.04), (.864, .012, 2.08))
    box('vision_panel_rim', 'steel', (-.16, .014, 1.10), (.204, .004, 1.50))
    box('vision_panel', 'frosted', (-.16, .017, 1.10), (.18, .004, 1.476))
    for z in (.98, 1.06):
        box('escutcheon', 'steel', (-.38, .021, z), (.05, .02, .05), .01)
    box('lever_base', 'steel', (-.38, .047, 1.06), (.02, .05, .02))
    box('lever', 'steel', (-.318, .077, 1.06), (.145, .02, .02), .008)
    collision(link, 'handle', (-.318, .05, 1.06), (.145, .08, .03))


def window(link):
    finish('frame', 'f8f6f1')
    finish('glazing', 'a4c5d3', .17, .18)
    finish('silver', 'cbcaca', .36, .55)
    finish('slats', '6f808d')
    collision(link, 'closed_window', (0, WALL_THICKNESS/2, HEIGHT/2),
              (WINDOW_WIDTH, WALL_THICKNESS, HEIGHT))
    box('sill', 'silver', (0, .005, .075), (WINDOW_WIDTH, .19, .15), .002, link)
    for x in (-.98, 0, .98):
        box('mullion', 'frame', (x, .045, (HEIGHT+.15)/2), (.04, .09, HEIGHT-.15))
    for z, h in ((.21, .12), (2.17, .38), (HEIGHT-.06, .12)):
        box('transom', 'frame', (0, .045, z), (1.92, .09, h))
    for sign in (-1, 1):
        x = sign*.49
        for z, h in ((1.125, 1.71), (2.62, .52)):
            box('pane', 'glazing', (x, .06, z), (.94, .012, h))
            for s in (-1, 1):
                box('stile', 'frame', (x+s*.43, .025, z), (.08, .06, h))
                box('rail', 'frame', (x, .025, z+s*(h/2-.035)), (.78, .06, .07))
        for i in range(16):
            box('blind', 'slats', (x, .04, 2.433+i*.025), (.78, .01, .01))
        box('handle_base', 'silver', (sign*.064, -.023, 1.075), (.022, .044, .024))
        box('window_handle', 'silver', (sign*.064, -.05, 1.02), (.018, .02, .135), .007)


def wall_screen(link):
    finish('bezel', '222225', .33)
    finish('display', '101116', .16, .23)
    box('bracket', 'bezel', (0, -.04, .12), (.55, .08, 1.04), link=link)
    box('wall_screen', 'bezel', (0, -.13, 0), (1.52, .10, .925), .009, link)
    box('screen', 'display', (0, -.182, 0), (1.465, .005, .825))
    box('camera', 'bezel', (0, -.185, .432), (.105, .02, .034))


def tv_screen(link):
    finish('frame', '16161a', .42)
    finish('glass', '0b0c11', .12, .24)
    box('television', 'frame', (0, 0, .405), (1.3, .04, .75), .006, link)
    box('display', 'glass', (0, -.021, .409), (1.276, .003, .717))
    for x in (-.49, .49):
        box('foot', 'frame', (x, 0, .008), (.035, .26, .016), link=link)
        box('post', 'frame', (x, 0, .023), (.03, .03, .014), link=link)


def export(folder, link, name, build, *args):
    clear()
    build(link, *args)
    path = f'assets/{name}.glb'
    bpy.ops.export_scene.gltf(filepath=str(folder / path), export_format='GLB', export_apply=True,
                              export_yup=False, export_animations=False)
    visual = ET.SubElement(link, 'visual')
    ET.SubElement(ET.SubElement(visual, 'geometry'), 'mesh', filename=path)
