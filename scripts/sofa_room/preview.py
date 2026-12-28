"""Render public Cycles previews of the assembled portable environment."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review
from refresh import refresh_views


VIEWS = review.CAMERAS['PUBLIC']


def main():
    draft = '--draft' in sys.argv
    folder = review.ROOT / '.sofa-room-review/public' if draft else review.ROOM / 'renders'
    settings = dict(blender=bpy.app.version_string, transform='Filmic', exposure=0,
                    world=[.85, .96, 1.1], lights=review.LIGHTS[-1:], seed=13,
                    samples=1 if draft else 4, resolution=[320, 240] if draft else [960, 720],
                    views=VIEWS, persistent=True)
    refresh_views(folder, settings, review.capture,
                  sources=[Path(__file__).resolve(), Path(review.__file__).resolve()])


if __name__ == '__main__':
    main()
