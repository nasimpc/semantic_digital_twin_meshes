"""Capture the open room through the portable loader. Run in background Blender."""
import argparse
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


def view(position, target, lens, reference, framing, *, portrait=False, near=.005, shift=0):
    return dict(position=position, target=target, lens_mm=lens, near_m=near, shift_y=shift,
                portrait=portrait, reference=reference + '.HEIC', framing=framing)


VIEWS = {
    'seating': view([5.02, .76, 1.48], [2.05, 3.2, 1.04], 25, 'sofa room2',
                    'Looking past the small sofas. The open top replaces the white ceiling.'),
    'tv': view([6.46, 1.22, 1.40], [6.68, 4.65, 1.13], 24, 'sofa room 13',
               'Pulled back to include the bench and more of the TV console.', portrait=True),
    'aisle': view([2.58, .86, 1.5], [6.6, 1.36, 1.01], 28, 'sofa_room10',
                  'Looking along the divider toward the chairs. The door side is open on the right.',
                  portrait=True),
    'robot': view([4.94, 1.12, .29], [2.30, 3.52, .55], 23, 'sofa_room6',
                  'Same approach at 29 cm. The small sofas obscure more of the stools.'),
    'front': view([2.15, 2.12, 1.17], [2.15, 4.12, .58], 26, 'large_sofa4',
                  'Straight on above the small sofas. The stools remain in the foreground.'),
    'rear': view([2.15, 6.32, 1.34], [2.15, 4.4, 1.34], 27, 'large_sofa2',
                 'Straight on with vertical lens shift. The camera looks through the window wall using a near clip.',
                 near=1.52, shift=-.28),
    'angle': view([4.04, 3.99, 1.51], [2.30, 4.14, .44], 26, 'large sofa5',
                  'Looking down the cushions from the right arm, slightly farther back.', portrait=True),
    'seam': view([1.84, 3.68, .592], [1.86, 3.82, .42], 35, 'large sofa5',
                 'Close crop of the first seat join from the front instead of along the sofa.'),
    'arm': view([3.25, 3.63, .855], [3.09, 3.81, .715], 35, 'large_sofa3',
                'The near arm fills the frame. Looking down at its front corner.'),
    'support': view([2.88, 3.54, .125], [2.9965, 3.76, .135], 23, 'large_sofa4',
                    'Right front blade at floor level. The reference looks down from standing height.'),
}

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
            if pose.get('detail') or name in ('seam', 'arm', 'support', 'small_arm'):
                graph = bpy.context.evaluated_depsgraph_get()
                hit, point, _, _, obj, _ = scene.ray_cast(graph, camera.location, direction)
                distance = (point - camera.location).length
                if not hit or not .1 <= distance <= .3:
                    raise ValueError(f'{name} missed at 10–30 cm: {obj}, {distance} m')
                if not pose.get('detail'):
                    subject = 'small_sofa_1' if name == 'small_arm' else 'large_sofa_1'
                    if obj not in bpy.data.objects[subject].children_recursive:
                        raise ValueError(f'{name} missed the sofa: {obj}')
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

        settings['views'] = dict(VIEWS,
            small_arm=view([1.135, 2.472, .872], [1.276, 2.316, .720], 35, 'small sofa3',
                           'The first small sofa, looking over the outer arm.'),
            small_rear=view([2.8, .71, 1.50], [2.8, 1.95, .50], 26, 'small sofa 1',
                            'Behind the second small sofa.', portrait=True),
            small_front=view([2.34, 3.10, 1.19], [3.90, 3.10, .455], 30, 'small sofa3',
                             'Above the stools, looking at the third small sofa.', portrait=True),
            console_gap=view([7.397, 2.561, .505], [7.58, 2.41, .405], 34, 'TV_self6',
                             'Detail of the panel gap in the TV console.'))
        # The divider screens this tight crop from the sofas. Keep the
        # adjacent furniture, screens and all architectural dependencies.
        controls = {'console_gap': ['tv_console', 'shelving_divider', 'chair', 'floor_lamp']}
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
