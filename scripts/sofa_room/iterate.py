"""Rebuild affected AICOR masters and refresh the assembled room."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from package_room import package

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROOM = ROOT / 'environments/aicor_sofa_room'
OBJECTS = ROOT / 'objects/sofa_room'
CACHE = ROOT / '.sofa-room-review' / 'iteration'
BLENDER = os.environ.get('BLENDER') or 'blender'
SOFAS = ('large_sofa', 'small_sofa')
RECIPES = {
    **dict.fromkeys(SOFAS, 'build furniture model leather panels load_in_blender'),
    'wooden_stool': 'wooden_stool oak',
    'floor_lamp': 'floor_lamp model',
    'shelving_divider': 'shelving_divider cabinet oak panels',
    'tv_console': 'tv_console cabinet oak',
}

PREVIEWS = {
    **dict.fromkeys(SOFAS, 'rest rear'),
    'wooden_stool': 'rest underside',
    'floor_lamp': 'rest underside',
    'shelving_divider': 'rest bench window_end aisle_end open bench_open',
    'tv_console': 'rest open',
}


def fingerprint(paths):
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            if p.is_file() else None for p in paths}


def blender(script, *args, export=True):
    threads = ['-t', '1'] if export else []
    # Ignore stale .pyc files even for equal-length edits in the same second.
    subprocess.run([BLENDER, '-b', *threads, '--factory-startup', '--python-exit-code', '1',
                    '--python-expr', f"import sys; sys.pycache_prefix={str(CACHE / 'unused')!r}; "
                    "sys.dont_write_bytecode=True", '-P', str(HERE / (script + '.py')), '--', *args],
                   check=True)


def meshes(folder):
    return [folder / node.get('filename') for node in ET.parse(folder / 'model.urdf').iter('mesh')]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--draft', action='store_true', help='draft room review, leave public previews pending')
    modes.add_argument('--skip-review', action='store_true', help='refresh standalone previews without room review')
    parser.add_argument('--no-reuse', action='store_true', help='start a fresh build in a disposable copy')
    modes.add_argument('--meshes-only', action='store_true', help='leave previews and review pending')
    args = parser.parse_args()
    if args.no_reuse:
        if CACHE.exists():
            parser.error('Use a clean copy without .sofa-room-review/iteration for --no-reuse')
        os.environ.pop('AICOR_CACHE_LEATHER', None)
    else:
        os.environ['AICOR_CACHE_LEATHER'] = '1'
    CACHE.mkdir(parents=True, exist_ok=True)
    version = subprocess.check_output([BLENDER, '--version'], text=True).split('build c flags')[0]

    def refresh(name, inputs, outputs, run):
        stamp = CACHE / (name + '.json')
        key = dict(version=version, inputs=fingerprint(inputs))
        if stamp.exists() and json.loads(stamp.read_text()) == dict(key, outputs=fingerprint(outputs)):
            print('Reuse', name, flush=True)
            return
        print('Build', name, flush=True)
        run()
        for path in outputs:
            if not path.is_file():
                raise FileNotFoundError(path)
        stamp.write_text(json.dumps(dict(key, outputs=fingerprint(outputs))))

    for kind, recipe in RECIPES.items():
        folder = OBJECTS / kind
        inputs = [HERE / (name + '.py') for name in recipe.split()]
        if kind in SOFAS:
            outputs = [folder / path for path in
                       (f'assets/{kind}.glb', 'model.urdf', 'semantics.json', 'load_in_blender.py')]
            refresh(kind, inputs, outputs, lambda: blender('build', kind))
        else:
            refresh(kind, inputs + [folder / 'model.urdf'], meshes(folder), lambda: blender(kind))
        if kind == 'floor_lamp':
            loader = HERE / 'load_in_blender.py'
            if not (folder / loader.name).exists() or loader.read_bytes() != (folder / loader.name).read_bytes():
                shutil.copyfile(loader, folder / loader.name)

        if not (args.meshes_only or args.draft):
            inputs = [HERE / 'render.py', HERE / 'model.py', folder / 'load_in_blender.py',
                      folder / 'semantics.json', folder / 'model.urdf', *meshes(folder)]
            outputs = [folder / 'renders' / f'{shot}.png' for shot in PREVIEWS[kind].split()]
            refresh(kind + '_previews', inputs, outputs, lambda: blender('render', kind, export=False))

    for kind in (*RECIPES, 'chair'):
        package(kind)
    sources = 'build_room package_room model room_fixtures displays windows room_shell oak cabinet'
    inputs = [HERE / (name + '.py') for name in sources.split()]
    inputs += [OBJECTS / kind / 'model.urdf' for kind in (*RECIPES, 'chair')]
    inputs += [OBJECTS / 'shelving_divider/load_in_blender.py', ROOT / 'NOTICE.md', ROOT / 'LICENSE.txt']
    outputs = [ROOM / path for path in ('environment.urdf', 'scene.json', 'trajectory.json',
               'load_in_blender.py', '_repository/NOTICE.md', '_repository/LICENSE.txt')]
    outputs += [ROOM / 'assets' / (kind + '.glb') for kind in ('window', 'room', 'wall_screen', 'tv_screen')]
    refresh('assembly', inputs, outputs, lambda: blender('build_room'))
    if not (args.meshes_only or args.skip_review):
        blender('review', 'current', *(['--draft'] if args.draft else []), export=False)


if __name__ == '__main__':
    main()
