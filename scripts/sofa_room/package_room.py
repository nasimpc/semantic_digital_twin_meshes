"""Refresh only changed files in the portable furniture copies."""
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
    for pattern in ('assets/*.glb', 'renders/*.png', 'load*_in_blender.py'):
        for path in source.glob(pattern):
            output = target / path.relative_to(source)
            output.parent.mkdir(exist_ok=True)
            write(output, path.read_bytes())
    return folder
