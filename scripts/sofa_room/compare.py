"""Build a private, offline contact sheet alongside the Cycles captures."""
import argparse
import hashlib
import json
from html import escape
from pathlib import Path

import PIL
import pillow_heif
from PIL import Image, ImageOps, ImageStat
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


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyse(photo, cache):
    key = [digest(photo), digest(Path(__file__)), PIL.__version__, pillow_heif.__version__]
    # Old sheets must keep displaying the exact reference they measured.
    identity = hashlib.sha256(json.dumps(key).encode()).hexdigest()
    decoded = cache / f'{identity}.png'
    stamp = decoded.with_suffix('.json')
    if decoded.exists() and stamp.exists():
        record = json.loads(stamp.read_text())
        if record['key'] == key and record['image'] == digest(decoded):
            return decoded, record['summary']
    with Image.open(photo) as source:
        image = ImageOps.exif_transpose(source)
        image.save(decoded)
        stats = ImageStat.Stat(image.convert('L'))
        summary = (f'{image.width} × {image.height} · mean luminance {stats.mean[0]:.1f}/255'
                   f' · standard deviation {stats.stddev[0]:.1f}')
    stamp.write_text(json.dumps(dict(key=key, image=digest(decoded), summary=summary)))
    return decoded, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft', action='store_true')
    parser.add_argument('--current', action='store_true', help='compare the latest incremental captures')
    args = parser.parse_args()
    folder = REVIEW / ('draft' if args.draft else 'full')
    stages = ['current' if args.current else 'before']
    settings = json.loads((folder / stages[0] / 'settings.json').read_text())
    if not args.current and (folder / 'after/settings.json').exists():
        stages.append('after')
    register_heif_opener()
    cache = REVIEW / 'references'
    cache.mkdir(exist_ok=True)
    sections = [HEADER, f"<p>Blender {settings['blender']} · Cycles · {settings['transform']}</p>"]
    references = {}
    for name, view in settings['views'].items():
        photo = PHOTOS / view['reference']
        if photo not in references:
            references[photo] = analyse(photo, cache)
        decoded, summary = references[photo]
        panels = [panel(f'{photo.name} · {summary}', '../references/' + decoded.name)]
        for stage in stages:
            panels.append(panel(stage.title(), f'{stage}/{name}.png'))
        distance = f" · {100 * view['distance_m']:.1f} cm" if 'distance_m' in view else ''
        sections.append(f"<section><h2>{escape(name)} · {view['lens_mm']} mm{distance}</h2>"
                        f"<p>{escape(view['framing'])}</p><div>{''.join(panels)}</div></section>")
    sheet = folder / ('current.html' if args.current else 'index.html')
    sheet.write_text('\n'.join(sections), encoding='utf-8')
    print(sheet)


if __name__ == '__main__':
    main()
