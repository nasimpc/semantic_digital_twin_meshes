"""Generate Z-up visual meshes and URDF primitives from the same link-local geometry."""
import json
import math
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OBJECTS = ROOT / 'objects' / 'sofa_room'
LOADER = Path(__file__).with_name('load_in_blender.py')

# sRGB, roughness, metallic and effective bulk density in kg/m³ (including voids).
FINISH = {
    'leather': ('181719', .39, 0, 85), 'piping': ('0f0d10', .32, 0, 80),
    'chrome': ('d4d7da', .24, .86, 3200), 'rubber': ('9c9b95', .72, 0, 1000),
}


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    color, roughness, metal, _ = FINISH[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    rgb = np.array(list(bytes.fromhex(color))) / 255.
    mat.diffuse_color = (*rgb**2.2, 1)
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metal
    if name == 'leather':
        # Bake tileable upholstery grain into the GLB for non-Blender viewers.
        n = 512
        grain = np.random.default_rng(42).normal(0, .068, (n, n))
        pixels = np.ones((n, n, 4), dtype=np.float32)
        pixels[:, :, :3] = np.clip(rgb * (1 + grain[:, :, None]), 0, 1)
        image = bpy.data.images.new(name + ' grain', n, n, alpha=False)
        image.pixels.foreach_set(pixels.ravel())
        image.pack()
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = image
        mat.node_tree.links.new(tex.outputs['Color'], shader.inputs['Base Color'])
    return mat


def numbers(values):
    return ' '.join(f'{v:.10g}' for v in values)


def origin(node, xyz):
    ET.SubElement(node, 'origin', xyz=numbers(xyz), rpy='0 0 0')


def dump(file, data):
    file.write_text(json.dumps(data, indent=2) + '\n')


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


class Model:
    def __init__(self, name, size, note):
        clear()
        self.name = name
        self.folder = OBJECTS / name
        (self.folder / 'assets').mkdir(parents=True, exist_ok=True)
        self.robot = ET.Element('robot', name=name)
        self.info = dict(units='metres', upAxis='Z', dimensions=size, notes=note,
                         surfaces=[], storage=[], joints={})
        self.link = ET.SubElement(self.robot, 'link', name=name)
        self.parts = []

    def surface(self, name, x, y, z, width, depth, *, collision):
        bounds = [x-width/2, x+width/2, y-depth/2, y+depth/2]
        self.info['surfaces'].append(dict(
            name=name, frame=self.name, height=z,
            bounds=[round(v, 7) for v in bounds], normal=[0, 0, 1], collision=collision,
        ))

    def part(self, name, finish, center, size, bevel=.002, *, collision=True, cushion=False):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Vector(a*b for a, b in zip(v.co, size))
        if cushion:
            # Tensioned upholstery with a shallow seat impression and small radial folds.
            top = max(bm.faces, key=lambda f: f.calc_center_median().z)
            bmesh.ops.subdivide_edges(bm, edges=list(top.edges), cuts=68, use_grid_fill=True)
            for v in bm.verts:
                x, y, z = v.co
                if z <= 0:
                    continue
                u, w = 2*x/size[0], 2*y/size[1]
                # Slightly offset wear patterns on neighbouring seats.
                r = math.hypot(u - .15*math.sin(7*center[0]), w+.2)
                folds = math.sin(35*r + 3*math.sin(5*u + center[0]*9))
                ripple = math.sin(19*math.atan2(w+.2, u) + 8*r)
                sag = .001 - .0032*math.exp(-7*r*r)
                v.co.z += max(0, (1-u*u)*(1-w*w)) * (sag + .0013*r*folds*ripple)
            for f in bm.faces:
                f.smooth = f.calc_center_median().z > size[2]*.4
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        if finish == 'leather':
            uv = mesh.uv_layers.new()
            for face in mesh.polygons:
                axis = max(range(3), key=lambda i: abs(face.normal[i]))
                a, b = [i for i in range(3) if i != axis]
                for i in face.loop_indices:
                    p = mesh.vertices[mesh.loops[i].vertex_index].co
                    uv.data[i].uv = ((p[a]+center[a])/.48, (p[b]+center[b])/.48)
        mesh.materials.append(material(finish))
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.location = center
        if bevel:
            edge = obj.modifiers.new('Edge radius', 'BEVEL')
            edge.width = min(bevel, min(size)*.46)
            edge.segments = 4 if bevel >= .008 else 2
            edge.harden_normals = True
            if not cushion:
                obj.modifiers.new('Face normals', 'WEIGHTED_NORMAL')
        if not collision:
            return
        node = ET.SubElement(self.link, 'collision', name=name)
        origin(node, center)
        geometry = ET.SubElement(node, 'geometry')
        x, y, z = size
        mass = x*y*z*FINISH[finish][3]
        ET.SubElement(geometry, 'box', size=numbers(size))
        diag = [(y*y+z*z)/12, (x*x+z*z)/12, (x*x+y*y)/12]
        self.parts.append((mass, np.array(center), mass*np.diag(diag)))

    def inertia(self):
        total = sum(m for m, _, _ in self.parts)
        center = sum(m*p for m, p, _ in self.parts) / total
        tensor = np.zeros((3, 3))
        for mass, pos, local in self.parts:
            d = pos - center
            tensor += local + mass*(np.dot(d, d)*np.eye(3) - np.outer(d, d))
        center[np.abs(center) < 1e-12] = 0
        tensor[np.abs(tensor) < 1e-12] = 0
        inertial = ET.SubElement(self.link, 'inertial')
        origin(inertial, center)
        mass = f'{total:.9g}'
        ET.SubElement(inertial, 'mass', value=mass)
        self.info['physics'] = dict(massKilograms=float(mass), massEstimated=True)
        ET.SubElement(inertial, 'inertia', **{
            'i'+'xyz'[i]+'xyz'[j]: f'{tensor[i,j]:.9g}' for i in range(3) for j in range(i, 3)
        })

    def save(self):
        self.inertia()
        path = f'assets/{self.name}.glb'
        bpy.ops.export_scene.gltf(filepath=str(self.folder / path), export_format='GLB',
                                  export_apply=True, export_yup=False,
                                  export_cameras=False, export_lights=False)
        visual = ET.SubElement(self.link, 'visual')
        ET.SubElement(ET.SubElement(visual, 'geometry'), 'mesh', filename=path)
        ET.indent(self.robot, space='  ')
        ET.ElementTree(self.robot).write(self.folder / 'model.urdf',
                                         encoding='utf-8', xml_declaration=True)
        dump(self.folder / 'semantics.json', self.info)
        shutil.copyfile(LOADER, self.folder / LOADER.name)
