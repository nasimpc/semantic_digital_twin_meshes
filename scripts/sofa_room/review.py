"""Capture the open room through the portable loader. Run in background Blender."""
import argparse
import hashlib
import json
import runpy
import shutil
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
ROOM = ROOT / 'environments' / 'aicor_sofa_room'


# Read the camera records afresh even for equal-length edits in one second.
CAMERAS = runpy.run_path(str(Path(__file__).with_name('cameras.py')))
VIEWS = CAMERAS['VIEWS']


# Locations and targets in room metres, power in watts, square size in metres.
LIGHTS = [
    dict(position=[2.6, 4.56, 2.65], target=[2, 2.35, .45], watts=165, size=2.2),
    dict(position=[6.65, 4.52, 2.56], target=[6.7, 2.3, .65], watts=110, size=1.6),
    dict(position=[3.6, .48, 3.2], target=[3.7, 3.6, .65], watts=235, size=3.5),
]


def aim(obj, pose):
    obj.location = pose['position']
    direction = Vector(pose['target']) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return direction.normalized()


def setup(scene, settings):
    scene.render.engine = 'CYCLES'
    scene.render.use_persistent_data = settings.get('persistent', False)
    scene.cycles.samples = settings['samples']
    scene.cycles.seed = settings['seed']
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = settings['transform']
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = settings['exposure']
    scene.view_settings.gamma = 1
    scene.world = bpy.data.worlds.new('Review')
    scene.world.color = settings['world']
    for light in settings['lights']:
        bpy.ops.object.light_add(type='AREA')
        obj = bpy.context.object
        obj.data.energy = light['watts']
        obj.data.size = light['size']
        aim(obj, light)
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    scene.camera.data.sensor_width = 36


def capture(folder, settings):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with tempfile.TemporaryDirectory() as temp:
        copy = shutil.copytree(ROOM, Path(temp) / 'standalone')
        runpy.run_path(str(copy / 'load_in_blender.py'), run_name='__main__')
        scene = bpy.context.scene
        setup(scene, settings)
        camera = scene.camera
        opened = False
        for name, pose in settings['views'].items():
            if opened != pose.get('opened', False):
                opened = pose.get('opened', False)
                bpy.context.window_manager.aicor_sofa_room_pose_target = 'ALL'
                bpy.ops.aicor_sofa_room.set_pose_preset(preset='OPEN' if opened else 'CLOSED')
            direction = aim(camera, pose)
            camera.data.lens = pose['lens_mm']
            camera.data.shift_y = pose['shift_y']
            camera.data.clip_start = pose['near_m']
            width, height = settings['resolution']
            if pose['portrait']:
                width, height = height, width
            scene.render.resolution_x, scene.render.resolution_y = width, height
            # Baselines captured before subject checks still need the same probes.
            subject = pose.get('subject', VIEWS.get(name, {}).get('subject'))
            if subject:
                graph = bpy.context.evaluated_depsgraph_get()
                hit, point, _, _, obj, _ = scene.ray_cast(graph, camera.location, direction)
                distance = (point - camera.location).length
                if not hit or not .1 <= distance <= .3:
                    raise ValueError(f'{name} missed at 10–30 cm: {obj}, {distance} m')
                # Blender adds numeric suffixes for repeated imported nodes.
                actual = f"{obj.parent.name}/{obj.name.split('.')[0]}" if obj.parent else obj.name
                if actual != subject:
                    raise ValueError(f'{name} expected {subject}, hit {actual}')
                print(f'{name}: {obj.name} at {distance:.4f} m', flush=True)
                pose['distance_m'] = round(distance, 5)
            scene.render.filepath = str(folder / f'{name}.png')
            bpy.ops.render.render(write_still=True)
    (folder / 'settings.json').write_text(json.dumps(settings, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['before', 'after', 'current'])
    parser.add_argument('--draft', action='store_true')
    parser.add_argument('--transform', choices=['Filmic', 'AgX'], help='before only (default Filmic)')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    folder = ROOT / '.sofa-room-review' / ('draft' if args.draft else 'full') / args.stage
    baseline = folder.parent / 'before' / 'settings.json'
    if args.stage != 'after':
        if args.stage == 'before' and baseline.exists():
            parser.error(f'Archive {folder.parent} before starting a new pair')
        settings = dict(blender=bpy.app.version_string, transform=args.transform or 'Filmic', exposure=0,
                        world=[.32, .34, .38], lights=LIGHTS, views=VIEWS, seed=13,
                        samples=1 if args.draft else 8,
                        resolution=[320, 240] if args.draft else [1600, 1200])
    else:
        if args.transform or not baseline.exists():
            parser.error('after requires a completed before capture and inherits its transform')
        settings = json.loads(baseline.read_text())
        if settings['blender'] != bpy.app.version_string:
            parser.error(f"Use Blender {settings['blender']} for this pair")

    if args.stage == 'current':
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from refresh import refresh_views

        settings['views'] = CAMERAS['CURRENT']
        # The divider screens the seating only in this verified camera and
        # layout. Use all masters after a camera, placement or anchor change.
        check = hashlib.sha256(json.dumps(settings['views']['console_gap'], sort_keys=True).encode())
        for filename in ('scene.json', 'trajectory.json', 'environment.urdf'):
            check.update((ROOM / filename).read_bytes())
        controls = {}
        if check.hexdigest() == 'dac83f742bb7bd437f32c9dfd3c74e72e74cc49e72401f4dc4f69c3cd52c85ff':
            controls['console_gap'] = ['tv_console', 'shelving_divider', 'chair', 'floor_lamp']
        refresh_views(folder, settings, capture, sources=[Path(__file__).resolve()], dependencies=controls)
        (folder / 'settings.json').write_text(json.dumps(settings, indent=2) + '\n')
        return

    # Keep the sheet pointing at a complete set while Cycles renders a new one.
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
        pending = Path(temp) / 'pending'
        capture(pending, settings)
        previous = Path(temp) / 'previous'
        if folder.exists():
            folder.rename(previous)
        try:
            pending.rename(folder)
        except OSError:
            if previous.exists():
                previous.rename(folder)
            raise


if __name__ == '__main__':
    main()
