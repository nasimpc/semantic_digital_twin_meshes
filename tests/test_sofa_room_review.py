"""Render the delivered room twice without access to the private photo library."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BLENDER = os.environ.get('BLENDER') or shutil.which('blender')


@unittest.skipUnless(BLENDER, 'set BLENDER to exercise Cycles')
class ReviewTests(unittest.TestCase):
    def test_repeatable_open_room_baseline(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for path in ('scripts/sofa_room', 'environments/aicor_sofa_room'):
                shutil.copytree(ROOT / path, root / path)
            command = [str(BLENDER), '-b', '--factory-startup', '--python-exit-code', '1',
                       '-P', 'scripts/sofa_room/review.py', '--']

            def render(stage):
                run = subprocess.run(command + [stage, '--draft'], cwd=root,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                self.assertEqual(run.returncode, 0, run.stdout[-1800:])

            render('before')
            before = root / '.sofa-room-review' / 'draft' / 'before'
            settings = json.loads((before / 'settings.json').read_text())
            self.assertEqual(set(settings['views']), {
                'seating', 'tv', 'aisle', 'robot', 'front', 'rear', 'angle', 'seam', 'arm', 'support',
            })
            for name, view in settings['views'].items():
                self.assertTrue(view['reference'] and view['framing'])
                self.assertTrue((before / f'{name}.png').read_bytes().startswith(b'\x89PNG'))
            for name in ('seam', 'arm', 'support'):
                self.assertTrue(.10 <= settings['views'][name]['distance_m'] <= .30)

            render('after')
            after = before.parent / 'after'
            self.assertEqual(json.loads((after / 'settings.json').read_text()), settings)
            for name in settings['views']:
                self.assertTrue((after / f'{name}.png').is_file())

            # A failed refresh must leave the last complete pair available.
            (root / 'environments').rename(root / 'unavailable')
            failed = subprocess.run(command + ['after', '--draft'], cwd=root, capture_output=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual(json.loads((after / 'settings.json').read_text()), settings)

    def test_public_details_and_camera_edit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for path in ('scripts/sofa_room', 'environments/aicor_sofa_room'):
                shutil.copytree(ROOT / path, root / path)

            def capture():
                run = subprocess.run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1',
                                      '-P', 'scripts/sofa_room/preview.py', '--', '--draft'],
                                     cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                self.assertEqual(run.returncode, 0, run.stdout[-1800:])
                return run.stdout

            log = capture()
            self.assertIn('stool: Corner band', log)
            self.assertIn('window_handles: Lever', log)
            cameras = root / 'scripts/sofa_room/cameras.py'
            cameras.write_text(cameras.read_text().replace('3.958', '3.957'))
            log = capture()
            self.assertIn('Render views: window_handles\n', log)
