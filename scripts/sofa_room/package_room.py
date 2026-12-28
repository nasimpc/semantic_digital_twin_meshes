"""Refresh only changed files in the portable furniture copies."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OBJECTS = ROOT / 'objects' / 'sofa_room'
ROOM = ROOT / 'environments' / 'aicor_sofa_room'


def write(path, data):
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)


def package(kind):
    source = OBJECTS / kind
    folder = source.relative_to(ROOT)
    target = ROOM / folder
    target.mkdir(parents=True, exist_ok=True)
    for filename in ('README.md', 'rights.json', 'semantics.json', 'model.urdf'):
        write(target / filename, (source / filename).read_bytes())
    # Three levels up now holds the room notice. Keep the chair's link to the repository.
    notice = (source / 'NOTICE.md').read_text()
    notice = notice.replace('(../../../NOTICE.md)', '(../../../_repository/NOTICE.md)')
    write(target / 'NOTICE.md', notice.encode())
    manifest = ROOT / '.sofa-room-review' / 'packages' / f'{kind}.json'
    previous = json.loads(manifest.read_text()) if manifest.exists() else {}
    current = {}
    patterns = ('assets/*.glb', 'renders/*.png', 'load*_in_blender.py')
    for pattern in patterns:
        for path in source.glob(pattern):
            output = target / path.relative_to(source)
            output.parent.mkdir(exist_ok=True)
            data = path.read_bytes()
            write(output, data)
            current[str(path.relative_to(source))] = hashlib.sha256(data).hexdigest()

    # Retire only outputs that we wrote and that nobody has edited since.
    # Enumerate candidates locally so cache entries cannot name arbitrary paths.
    for pattern in patterns:
        for path in target.glob(pattern):
            name = str(path.relative_to(target))
            if name in current or name not in previous or not path.is_file() or path.resolve() != path:
                continue
            if hashlib.sha256(path.read_bytes()).hexdigest() == previous[name]:
                path.unlink()
    manifest.parent.mkdir(parents=True, exist_ok=True)
    write(manifest, json.dumps(current, sort_keys=True).encode())
    return folder
