"""Generate every icon size from the official STRESS BLAST!! artwork.

  python3 tools/icons.py [source.png]

Writes:
  native/ios/StressBlast/Assets.xcassets/AppIcon.appiconset/   (iOS, square, no mask)
  native/android/app/src/main/res/mipmap-*/                    (legacy launcher + round)
  assets/icon-192.png, assets/icon-512.png, assets/icon-180.png (web / store / preview)
  preview/icon-1024-masked.png, preview/icon-sizes.png         (how it looks once masked)

The artwork is converted to RGB, so "no alpha" is satisfied for the App Store
icon. iOS applies its own superellipse mask; Android legacy icons are rounded here
because launchers do not mask them.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

R = Path(__file__).resolve().parents[1]
# D8.1: prefer the original-quality 1024px RGB master when installed.
FULL = R / 'assets/icon-starfield-master.png'
PREVIEW = R / 'assets/icon-starfield-preview.webp'
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else (FULL if FULL.is_file() else PREVIEW)
if not SRC.is_file():
    raise SystemExit(f'Icon artwork missing: {SRC}')
if SRC == PREVIEW:
    print('Using compact 512px starfield artwork; install icon-starfield-master.png for full-quality release.')


MASTER = 1024
art = Image.open(SRC).convert('RGB')
# Keep the beam centred and square whatever the source aspect is.
side = min(art.size)
art = art.crop(((art.width - side) // 2, (art.height - side) // 2,
                (art.width + side) // 2, (art.height + side) // 2))
master = art.resize((MASTER, MASTER), Image.LANCZOS)


def save(img, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=True)
    print('wrote', path.relative_to(R), img.size)


def rounded(img, radius_ratio=0.2237):
    """Squircle-ish rounded square for Android legacy icons and previews."""
    size = img.size[0]
    mask = Image.new('L', (size * 4, size * 4), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size * 4 - 1, size * 4 - 1], radius=int(size * 4 * radius_ratio), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def circle(img):
    size = img.size[0]
    mask = Image.new('L', (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


# ---------------------------------------------------------------- iOS
IOS = [
    ('iphone', '20x20', 2, 40), ('iphone', '20x20', 3, 60),
    ('iphone', '29x29', 2, 58), ('iphone', '29x29', 3, 87),
    ('iphone', '40x40', 2, 80), ('iphone', '40x40', 3, 120),
    ('iphone', '60x60', 2, 120), ('iphone', '60x60', 3, 180),
    ('ipad', '20x20', 1, 20), ('ipad', '20x20', 2, 40),
    ('ipad', '29x29', 1, 29), ('ipad', '29x29', 2, 58),
    ('ipad', '40x40', 1, 40), ('ipad', '40x40', 2, 80),
    ('ipad', '76x76', 1, 76), ('ipad', '76x76', 2, 152),
    ('ipad', '83.5x83.5', 2, 167),
    ('ios-marketing', '1024x1024', 1, 1024),
]
appicon = R / 'native/ios/StressBlast/Assets.xcassets/AppIcon.appiconset'
names = {}
for idiom, size, scale, px in IOS:
    name = f'icon-{px}.png'
    names.setdefault(px, name)
    save(master.resize((px, px), Image.LANCZOS), appicon / name)
(appicon / 'Contents.json').write_text(
    '{\n  "images" : [\n' + ',\n'.join(
        f'    {{\n      "filename" : "{names[px]}",\n      "idiom" : "{idiom}",\n'
        f'      "scale" : "{scale}x",\n      "size" : "{size}"\n    }}'
        for idiom, size, scale, px in IOS) + '\n  ],\n  "info" : {\n    "author" : "xcode",\n    "version" : 1\n  }\n}\n')
(R / 'native/ios/StressBlast/Assets.xcassets/Contents.json').write_text(
    '{\n  "info" : {\n    "author" : "xcode",\n    "version" : 1\n  }\n}\n')

# ---------------------------------------------------------------- Android
ANDROID = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
for bucket, px in ANDROID.items():
    d = R / f'native/android/app/src/main/res/mipmap-{bucket}'
    base = master.resize((px, px), Image.LANCZOS)
    save(rounded(base), d / 'ic_launcher.png')
    save(circle(base), d / 'ic_launcher_round.png')

# ---------------------------------------------------------------- web / store / preview
save(master.resize((192, 192), Image.LANCZOS), R / 'assets/icon-192.png')
save(master.resize((512, 512), Image.LANCZOS), R / 'assets/icon-512.png')
save(master.resize((180, 180), Image.LANCZOS), R / 'assets/icon-180.png')
save(master.resize((1024, 1024), Image.LANCZOS), R / 'assets/icon-1024.png')
save(rounded(master.resize((512, 512), Image.LANCZOS)), R / 'preview/icon-512-masked.png')

sheet = Image.new('RGB', (760, 260), (10, 13, 25))
x = 20
for px in (180, 120, 80, 60, 40):
    sheet.paste(rounded(master.resize((px, px), Image.LANCZOS)), (x, 60 + (180 - px) // 2), rounded(master.resize((px, px), Image.LANCZOS)))
    x += px + 26
(R / 'preview').mkdir(parents=True, exist_ok=True)
sheet.save(R / 'preview/icon-sizes.png', optimize=True)
print('wrote preview/icon-sizes.png')
