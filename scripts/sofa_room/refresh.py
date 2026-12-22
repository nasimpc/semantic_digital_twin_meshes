"""Reuse individual room captures across local review and preview runs."""
import hashlib
import json
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ROOM = ROOT / 'environments/aicor_sofa_room'
CACHE = ROOT / '.sofa-room-review/iteration'


def digest(path):
    if path.is_file():
        return hashlib.sha256(path.read_bytes()).hexdigest()


def refresh_views(folder, settings, capture, *, sources=(), dependencies=None):
    """Render stale PNGs together. Keep stamps and measured poses outside the bundle.

    A dependencies entry lists all contributing furniture types for one view.
    Unknown views depend on everything. Room geometry, poses, lights, loaders
    and fixtures are always included. capture receives a folder and settings
    containing only the affected views and may annotate those poses in place.
    """
    folder.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    group = hashlib.sha256(str(folder.relative_to(ROOT)).encode()).hexdigest()
    stamp = CACHE / f'views-{group}.json'
    old = json.loads(stamp.read_text()) if stamp.exists() else {}
    common = {key: value for key, value in settings.items() if key != 'views'}
    common['scripts'] = {str(p.relative_to(ROOT)): digest(p) for p in (Path(__file__), *sources)}
    assets = {}
    for path in ROOM.rglob('*'):
        if path.suffix not in ('.glb', '.urdf', '.json', '.py'):
            continue
        rel = path.relative_to(ROOM)
        kind = rel.parts[2] if rel.parts[:2] == ('objects', 'sofa_room') else 'room'
        assets.setdefault(kind, {})[str(rel)] = digest(path)

    records = {}
    changed = {}
    for name, pose in settings['views'].items():
        kinds = (dependencies or {}).get(name, assets.keys())
        inputs = {kind: assets[kind] for kind in {'room', *kinds}}
        data = json.dumps([common, inputs, pose], sort_keys=True).encode()
        key = hashlib.sha256(data).hexdigest()
        previous = old.get(name, {})
        image = folder / f'{name}.png'
        if previous.get('key') == key and image.is_file() and previous['image'] == digest(image):
            records[name] = previous
            pose.update(previous['pose'])
        else:
            changed[name] = pose
            records[name] = dict(key=key, pose=pose)

    if changed:
        print('Render views:', *changed, flush=True)
        with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
            capture(Path(temp), dict(settings, views=changed))
            for name in changed:
                path = Path(temp) / f'{name}.png'
                records[name]['image'] = digest(path)
                path.replace(folder / path.name)
    if old != records:
        stamp.write_text(json.dumps(records))
    return list(changed)
