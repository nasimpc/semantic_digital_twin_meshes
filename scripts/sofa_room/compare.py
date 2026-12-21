"""Build a private, offline contact sheet alongside the Cycles captures."""
import argparse
import json
from html import escape
from pathlib import Path

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener


ROOT = Path(__file__).resolve().parents[2]
PHOTOS = ROOT / 'heic_images'
REVIEW = ROOT / '.sofa-room-review'

HEADER = """<!doctype html>
<meta charset="utf-8">
<title>AICOR sofa room · Private comparison</title>
<style>
body { margin: 3vw; background: #232426; color: #eee; font: 16px system-ui }
section { margin: 3em 0 }
h2 { text-transform: capitalize; margin-bottom: 0 }
div { display: flex; gap: 1em }
figure { margin: 0; flex: 1; min-width: 0 }
figcaption { padding: .5em 0; color: #afc9df }
img { display: block; width: 100%; cursor: zoom-in }
label { display: block; overflow: auto; max-height: 82vh }
input { position: absolute; opacity: 0 }
input:focus-visible + img { outline: 2px solid white; outline-offset: -2px }
input:checked + img { width: auto; cursor: zoom-out }
</style>
<h1>AICOR sofa room · Private comparison</h1>
<p>Click an image to inspect it at 100%. Scroll within each frame to compare details.</p>
"""


def panel(caption, path):
    return f"""<figure><figcaption>{escape(caption)}</figcaption>
<label><input type="checkbox"><img loading="lazy" src="{escape(path)}" alt="{escape(caption)}"></label>
</figure>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft', action='store_true')
    args = parser.parse_args()
    folder = REVIEW / ('draft' if args.draft else 'full')
    settings = json.loads((folder / 'before/settings.json').read_text())
    stages = ['before']
    if (folder / 'after/settings.json').exists():
        stages.append('after')
    register_heif_opener()
    cache = REVIEW / 'references'
    cache.mkdir(exist_ok=True)
    sections = [HEADER, f"<p>Blender {settings['blender']} · Cycles · {settings['transform']}</p>"]
    for name, view in settings['views'].items():
        photo = PHOTOS / view['reference']
        decoded = cache / (photo.stem + '.png')
        if not decoded.exists() or photo.stat().st_mtime_ns > decoded.stat().st_mtime_ns:
            with Image.open(photo) as image:
                ImageOps.exif_transpose(image).save(decoded)
        panels = [panel(photo.name, '../references/' + decoded.name)]
        for stage in stages:
            panels.append(panel(stage.title(), f'{stage}/{name}.png'))
        distance = f" · {100 * view['distance_m']:.1f} cm" if 'distance_m' in view else ''
        sections.append(f"<section><h2>{escape(name)} · {view['lens_mm']} mm{distance}</h2>"
                        f"<p>{escape(view['framing'])}</p><div>{''.join(panels)}</div></section>")
    sheet = folder / 'index.html'
    sheet.write_text('\n'.join(sections), encoding='utf-8')
    print(sheet)


if __name__ == '__main__':
    main()
