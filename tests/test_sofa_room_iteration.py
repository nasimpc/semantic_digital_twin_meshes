"""Exercise the local authoring CLI in a disposable checkout."""
import hashlib
import json
import os
import re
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

            def build(*, shared_maps=False):
                run = subprocess.run([sys.executable, 'scripts/sofa_room/iterate.py', '--meshes-only'],
                                     cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                self.assertEqual(run.returncode, 0, run.stdout[-1800:])
                if shared_maps:
                    self.assertIn('Reuse leather maps', run.stdout)
                return {p.relative_to(root): (digest(p), p.stat().st_mtime_ns if p.suffix == '.glb' else None)
                        for base in ('objects', 'environments') for p in (root / base).rglob('*')
                        if p.suffix in ('.glb', '.urdf', '.json', '.png')}

            before = build(shared_maps=True)
            self.assertEqual(build(), before)
            finish = root / 'scripts/sofa_room/leather.py'
            for old, new in (('ROUGHNESS = .366', 'ROUGHNESS = .398'), ('171516', '231a18')):
                original = finish.stat()
                finish.write_text(finish.read_text().replace(old, new))
                os.utime(finish, ns=(original.st_atime_ns, original.st_mtime_ns))
                after = build(shared_maps=True)
                expected = set()
                for kind in ('large_sofa', 'small_sofa'):
                    master = Path(f'objects/sofa_room/{kind}/assets/{kind}.glb')
                    bundled = 'environments/aicor_sofa_room' / master
                    self.assertNotEqual(before[master][0], after[master][0])
                    self.assertEqual(after[master][0], after[bundled][0])
                    expected.update([master, bundled])
                self.assertEqual({p for p in before if before[p] != after[p]}, expected)
                before = after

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
            self.assertGreater(fixed['robot'], changed['robot'])
            self.assertEqual(fixed, dict(changed, robot=fixed['robot']))

            cameras = root / 'scripts/sofa_room/cameras.py'
            original = cameras.read_text()
            cameras.write_text(original.replace('7.397', '7.396'))
            shifted = capture()
            self.assertGreater(shifted['console_gap'], fixed['console_gap'])
            self.assertEqual(shifted, dict(fixed, console_gap=shifted['console_gap']))

            # A stool in front of the console now contributes to the crop.
            cameras.write_text(original)
            room = root / 'environments/aicor_sofa_room'
            scene = room / 'scene.json'
            layout = json.loads(scene.read_text())
            stool = next(o for o in layout['objects'] if o['id'] == 'wooden_stool_1')
            stool['spawn'][:2] = [7.35, 2.40]
            scene.write_text(json.dumps(layout))
            poses = room / 'trajectory.json'
            trajectory = json.loads(poses.read_text())
            trajectory['objects'][0][stool['id']] = stool['spawn']
            poses.write_text(json.dumps(trajectory))
            moved = capture()
            model = room / stool['urdf']
            model.write_text(model.read_text() + '\n')
            self.assertGreater(capture()['console_gap'], moved['console_gap'])


class ComparisonTests(unittest.TestCase):
    def test_reference_edit_with_preserved_timestamp_updates_native_review(self):
        try:
            from PIL import Image
            import pillow_heif
        except ImportError:
            self.skipTest('install Pillow and pillow-heif to check reference analysis')
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            script = 'scripts/sofa_room/compare.py'
            (root / script).parent.mkdir(parents=True)
            shutil.copyfile(ROOT / script, root / script)
            photo = root / 'heic_images/sample.HEIC'
            photo.parent.mkdir()
            folder = root / '.sofa-room-review/draft/current'
            folder.mkdir(parents=True)
            (folder / 'settings.json').write_text(
                '{"blender":"3.6","transform":"Filmic","views":{"angle":'
                '{"reference":"sample.HEIC","framing":"angle","lens_mm":26}}}')
            pair = folder.parent / 'before'
            shutil.copytree(folder, pair)

            def reference(sheet):
                return folder.parent / re.search(r'<img [^>]*src="([^"]+)"', sheet).group(1)

            def compare(current=True):
                flags = ['--current'] if current else []
                run = subprocess.run([sys.executable, script, '--draft', *flags],
                                     cwd=root, capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stderr)
                return (folder.parent / ('current.html' if current else 'index.html')).read_text()

            Image.new('RGB', (160, 90), 'black').save(photo, format='PNG')
            original = photo.stat()
            archive = compare(current=False)
            image = reference(archive)
            self.assertIn('160 × 90', archive)
            before = image.stat().st_mtime_ns
            compare()
            self.assertEqual(before, image.stat().st_mtime_ns)
            Image.new('RGB', (180, 90), 'white').save(photo, format='PNG')
            os.utime(photo, ns=(original.st_atime_ns, original.st_mtime_ns))
            latest = compare()
            self.assertIn('180 × 90', latest)
            with Image.open(reference((folder.parent / 'index.html').read_text())) as decoded:
                self.assertEqual(decoded.size, (160, 90))
                self.assertEqual(decoded.getpixel((0, 0)), (0, 0, 0))
            with Image.open(reference(latest)) as decoded:
                self.assertEqual(decoded.size, (180, 90))


class PackagingTests(unittest.TestCase):
    def test_retire_only_previous_unmodified_package_outputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            scripts = root / 'scripts/sofa_room'
            shutil.copytree(ROOT / 'scripts/sofa_room', scripts)
            folder = Path('objects/sofa_room/floor_lamp')
            source = root / folder
            bundle = root / 'environments/aicor_sofa_room' / folder
            shutil.copytree(ROOT / folder, source)

            def package():
                subprocess.run([sys.executable, '-c', "from package_room import package; package('floor_lamp')"],
                               cwd=scripts, check=True)

            old = ('renders/old.png', 'assets/old.glb', 'load_old_in_blender.py', 'renders/edited.png')
            for path in old:
                (source / path).write_bytes(b'old')
            package()
            (bundle / 'renders/edited.png').write_bytes(b'local edits')
            (bundle / 'renders/personal.png').write_bytes(b'personal')
            for path in old:
                (source / path).rename(source / path.replace('old', 'new').replace('edited', 'other'))
            package()
            for path in old[:3]:
                self.assertFalse((bundle / path).exists())
                self.assertEqual((bundle / path.replace('old', 'new')).read_bytes(), b'old')
            self.assertEqual((bundle / 'renders/edited.png').read_bytes(), b'local edits')
            self.assertEqual((bundle / 'renders/personal.png').read_bytes(), b'personal')
