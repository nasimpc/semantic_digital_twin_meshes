"""Exercise the local authoring CLI in a disposable checkout."""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BLENDER = os.environ.get('BLENDER') or shutil.which('blender')


def digest(path):
    return hashlib.sha256(path.read_bytes()).digest()


@unittest.skipUnless(BLENDER, 'set BLENDER to rebuild the room')
class IterationTests(unittest.TestCase):
    def test_shared_leather_edit_reaches_both_masters_and_only_their_copies(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for path in ('scripts/sofa_room', 'objects/sofa_room', 'environments/aicor_sofa_room'):
                shutil.copytree(ROOT / path, root / path)
            for path in ('NOTICE.md', 'LICENSE.txt'):
                shutil.copyfile(ROOT / path, root / path)

            def build():
                run = subprocess.run([sys.executable, 'scripts/sofa_room/iterate.py', '--meshes-only'],
                                     cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                self.assertEqual(run.returncode, 0, run.stdout[-1800:])
                return {p.relative_to(root): (digest(p), p.stat().st_mtime_ns if p.suffix == ".glb" else None)
                        for base in ('objects', 'environments') for p in (root / base).rglob('*')
                        if p.suffix in ('.glb', '.urdf', '.json', '.png')}

            before = build()
            self.assertEqual(build(), before)
            finish = root / 'scripts/sofa_room/leather.py'
            original = finish.stat()
            finish.write_text(finish.read_text().replace('.028*grain', '.032*grain'))
            os.utime(finish, ns=(original.st_atime_ns, original.st_mtime_ns))
            after = build()
            expected = set()
            for kind in ('large_sofa', 'small_sofa'):
                master = Path(f'objects/sofa_room/{kind}/assets/{kind}.glb')
                bundled = 'environments/aicor_sofa_room' / master
                self.assertNotEqual(before[master][0], after[master][0])
                self.assertEqual(after[master][0], after[bundled][0])
                expected.update([master, bundled])
            self.assertEqual({p for p in before if before[p] != after[p]}, expected)

    def test_room_refresh_keeps_unrelated_detail_and_repairs_missing_view(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for path in ('scripts/sofa_room', 'environments/aicor_sofa_room'):
                shutil.copytree(ROOT / path, root / path)
            current = root / '.sofa-room-review/draft/current'

            def capture():
                run = subprocess.run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1',
                                      '-P', 'scripts/sofa_room/review.py', '--', 'current', '--draft'],
                                     cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                self.assertEqual(run.returncode, 0, run.stdout[-1800:])
                return {p.stem: p.stat().st_mtime_ns for p in current.glob('*.png')}

            before = capture()
            self.assertTrue({'seating', 'robot', 'seam', 'small_arm', 'console_gap'} <= before.keys())
            self.assertEqual(before, capture())
            model = root / 'environments/aicor_sofa_room/objects/sofa_room/small_sofa/model.urdf'
            model.write_text(model.read_text() + '\n')
            changed = capture()
            for name in ('seating', 'robot', 'small_arm'):
                self.assertGreater(changed[name], before[name])
            self.assertEqual(changed['console_gap'], before['console_gap'])
            (current / 'robot.png').unlink()
            fixed = capture()
            self.assertGreater(fixed.pop('robot'), changed.pop('robot'))
            self.assertEqual(fixed, changed)
