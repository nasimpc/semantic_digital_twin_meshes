"""Render public Cycles previews of the assembled portable environment."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review
from refresh import refresh_views


def shot(position, target, lens, *, detail=False, opened=False):
    return dict(position=position, target=target, lens_mm=lens, near_m=.005, shift_y=0,
                portrait=False, detail=detail, opened=opened)


VIEWS = {
    'seating': review.VIEWS['seating'],
    'bench': shot([6.46, .74, 1.46], [6.68, 4.65, 1.01], 23),
    'robot': review.VIEWS['robot'],
    'chairs': shot([6.26, .4, .86], [7.6, .94, .31], 32),
    'seam': review.VIEWS['seam'],
    'small_arm': shot([1.135, 2.472, .872], [1.276, 2.316, .720], 35),
    'stool': shot([1.775, 2.733, .46], [1.625, 2.885, .35], 23, detail=True),
    'chair': shot([7.24, .225, .603], [7.44, .373, .477], 28, detail=True),
    'lamp': shot([.54, 4.14, 1.744], [.399, 4.316, 1.891], 31, detail=True),
    'divider': shot([6.12, 3.317, .592], [5.973, 3.424, .437], 36, detail=True),
    'console': shot([7.33, 2.90, .61], [7.57, 2.81, .497], 30, detail=True),
    'wall_display': shot([.346, 2.756, 1.66], [.19, 2.95, 1.704], 32, detail=True),
    'tv_display': shot([7.61, 2.103, .703], [7.77, 2.32, .627], 24, detail=True),
    'window_handles': shot([3.958, 4.669, 1.058], [3.955, 4.90, 1.032], 32, detail=True),
    'window_corner': shot([4.682, 4.78, 1.832], [4.785, 4.95, 1.942], 32, detail=True),
    'carpet': shot([.204, 2.50, .134], [.03, 2.56, 0], 32, detail=True),
    'sockets': shot([.169, 3.126, .247], [.04, 2.95, .175], 28, detail=True),
    'open_console': shot([5.96, 2.74, 1.27], [7.58, 2.83, .56], 21, opened=True),
    'open_divider': shot([2.57, 3.41, 1.58], [5.57, 3.28, 1.03], 25, opened=True),
    'open_bench': shot([7.33, 1.642, 1.193], [5.88, 2.17, .426], 24, opened=True),
}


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
