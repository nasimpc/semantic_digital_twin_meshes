"""Reconstruct the embossed black hide from measured grain statistics."""
import hashlib
import os
from pathlib import Path

import bpy
import numpy as np


TILE_METRES = .256
ROUGHNESS = .366


def grain_maps(rgb, roughness):
    # RMS Fourier amplitudes measured on the near arm, not a crop of the photo.
    # Radial bins are cycles/mm. Angular bins start at +X and span half a turn.
    radial = [.275, .405, .765, 1, .782, .502, .328, .252, .190,
              .154, .128, .111, .095, .086, .071]
    angular = [.715, .762, .801, .884, .899, 1.097, 1.339, 1.189,
               1.311, 1.320, .939, .745]
    n = 1024
    rng = np.random.default_rng(42)
    freq = np.fft.fftfreq(n, d=TILE_METRES*1000/n)
    u, v = np.meshgrid(freq, freq)
    radius = np.hypot(u, v)
    profile = np.interp(radius, np.arange(len(radial))*.1+.15, radial, left=0, right=0)
    profile *= np.interp(np.arctan2(v, u), np.arange(len(angular))*np.pi/12, angular,
                         period=np.pi)

    def field(weight):
        noise = np.fft.fft2(rng.standard_normal(radius.shape))
        value = np.fft.ifft2(noise*weight).real
        return value / value.std()

    # New phases remove the photographed shading. Keep the raised grain broad
    # and flatten its peaks, leaving small creases between them.
    grain = np.tanh(.78*field(profile))
    wear = field(np.exp(-(radius/.035)**2))
    colour = rgb * (1 + .054*grain + .012*wear)[:, :, None]
    rough = np.clip(roughness - .028*grain - .008*wear, .24, .52)
    slopes = [.082*(np.roll(grain, 1, axis) - np.roll(grain, -1, axis)) for axis in (1, 0)]
    normal = np.stack([*slopes, np.ones_like(grain)], axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    return colour, normal*.5+.5, rough


def shared_maps(rgb, roughness):
    # The authoring CLI enables this cache only for incremental builds.
    if not os.environ.get('AICOR_CACHE_LEATHER'):
        return grain_maps(rgb, roughness)
    source = Path(__file__).resolve()
    cache = source.parents[2] / '.sofa-room-review/iteration'
    cache.mkdir(parents=True, exist_ok=True)
    inputs = (rgb.tolist(), roughness, np.__version__, bpy.app.version_string)
    key = hashlib.sha256(source.read_bytes() + repr(inputs).encode()).hexdigest()
    path = cache / 'leather.npz'
    stamp = path.with_suffix('.txt')
    if stamp.exists() and path.exists():
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if stamp.read_text() == key + digest:
            print('Reuse leather maps')
            with np.load(path, allow_pickle=False) as data:
                return data['colour'], data['normal'], data['rough']
    print('Build leather maps')
    colour, normal, rough = grain_maps(rgb, roughness)
    np.savez(path, colour=colour, normal=normal, rough=rough)
    stamp.write_text(key + hashlib.sha256(path.read_bytes()).hexdigest())
    return colour, normal, rough


def upholstery(tree, shader, rgb, roughness):
    def texture(name, values, *, colour=False):
        h, w, _ = values.shape
        image = bpy.data.images.new(name, w, h, alpha=False, is_data=not colour)
        pixels = np.ones((h, w, 4), dtype=np.float32)
        pixels[:, :, :3] = values
        image.pixels.foreach_set(pixels.ravel())
        image.pack()
        tex = tree.nodes.new('ShaderNodeTexImage')
        tex.image = image
        return tex.outputs['Color']

    colour, normal, rough = shared_maps(rgb, roughness)
    tree.links.new(texture('Hide', colour, colour=True), shader.inputs['Base Color'])
    bump = tree.nodes.new('ShaderNodeNormalMap')
    tree.links.new(texture('Embossing', normal), bump.inputs['Color'])
    tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    channels = tree.nodes.new('ShaderNodeSeparateColor')
    tree.links.new(texture('Roughness', rough[:, :, None]), channels.inputs[0])
    tree.links.new(channels.outputs[1], shader.inputs['Roughness'])
