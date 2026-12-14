"""No.001-D7 deep-space backdrop: procedural nebula, star clusters and dust lanes.

  python3 tools/prepare_D7_sky.py

Writes `assets/sky_d7.jpg` (2048x1024, the same size as the D5 sky so the GPU texture
budget stays at 20 MiB). Everything is generated here — no external imagery — and the
in-app credits say so: layered emission nebulae with domain warping, dark dust lanes,
a faint galactic band and three sizes of stars, including the granular stardust that
reads as depth when the shader parallaxes it.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

R = Path(__file__).resolve().parents[1]
A = R / 'assets'
W, H = 2048, 1024


def value_noise(rng, size, octaves=5, base=4):
    """Fractal value noise, computed at `size` resolution by bicubic upsampling."""
    out = np.zeros((size[1], size[0]), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        levels = base * 2 ** o
        g = rng.random((max(2, levels // 2), max(2, levels))).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize(size, Image.Resampling.BICUBIC)
        out += np.asarray(img, dtype=np.float32) / 255.0 * amp
        total += amp
        amp *= 0.55
    return out / total


def main():
    rng = np.random.default_rng(20261214)
    size = (W, H)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    u = x / W
    v = y / H

    # domain-warped fractal fields give the filaments their curl
    warp_x = value_noise(rng, size, 4, 3)
    warp_y = value_noise(rng, size, 4, 3)
    uu = u + (warp_x - .5) * .16
    vv = v + (warp_y - .5) * .16
    cloud = value_noise(rng, size, 6, 4) * .65 + value_noise(rng, size, 5, 9) * .35
    fine = value_noise(rng, size, 5, 16)
    detail = value_noise(rng, size, 4, 40)

    # galactic band: brightest across the middle, tilted
    band = np.exp(-((vv - (.46 + .16 * np.sin(uu * 5.4) + .05 * np.sin(uu * 13.1))) / (.16 + .07 * cloud)) ** 2)
    filament = np.clip((cloud - .40) * 2.2, 0, 1) ** 1.7 * band
    dense = np.clip((fine - .52) * 2.6, 0, 1) ** 1.4 * band

    # colour regions: cold blue nebula left, violet core, warm magenta right
    blue = np.exp(-(((uu - .18) / .34) ** 2 + ((vv - .58) / .40) ** 2))
    violet = np.exp(-(((uu - .50) / .30) ** 2 + ((vv - .40) / .34) ** 2))
    magenta = np.exp(-(((uu - .84) / .26) ** 2 + ((vv - .55) / .30) ** 2))
    teal = np.exp(-(((uu - .62) / .16) ** 2 + ((vv - .78) / .18) ** 2)) * .55

    rgb = np.zeros((H, W, 3), np.float32)
    rgb += filament[..., None] * (blue[..., None] * np.array([.10, .33, .95]) * 1.55
                                  + violet[..., None] * np.array([.52, .28, 1.0]) * 1.35
                                  + magenta[..., None] * np.array([.92, .26, .72]) * 1.30
                                  + teal[..., None] * np.array([.10, .72, .66]) * .95)
    rgb += dense[..., None] * (np.array([.55, .52, .95]) * .55)
    rgb += (filament * .35)[..., None] * np.array([.10, .16, .30])   # faint haze

    # dark dust lanes carved through the emission
    dust = np.clip((value_noise(rng, size, 5, 7) - .46) * 2.4, 0, 1) * band
    rgb *= (1 - dust[..., None] * .78)

    # granular stardust: many faint points, denser inside the band
    for scale, count, gain, sigma in ((1.0, 42000, .55, .55), (2.0, 9000, .9, .75), (3.0, 2200, 1.5, 1.0)):
        px = rng.integers(0, W, count)
        py = rng.integers(0, H, count)
        bright = rng.random(count) ** 3.2
        weight = (band[py, px] * .85 + .15)
        for ch in range(3):
            tint = [1.0, .96, .92][ch] if ch == 0 else [.86, .92, 1.0][ch]
            np.add.at(rgb[..., ch], (np.clip(py, 0, H - 1), np.clip(px, 0, W - 1)),
                      bright * gain * weight * tint * .9)

    # a handful of bright foreground stars with soft halos
    halo = np.zeros((H, W), np.float32)
    for _ in range(46):
        px, py = rng.integers(10, W - 10), rng.integers(10, H - 10)
        rad = rng.uniform(1.4, 3.4)
        r0 = int(max(4, rad * 4))
        yy, xx = np.mgrid[-r0:r0 + 1, -r0:r0 + 1]
        d2 = (xx ** 2 + yy ** 2) / (rad * 4.2) ** 2
        stamp = np.exp(-d2 * 3.2)
        ys, xs = slice(max(0, py - r0), min(H, py + r0 + 1)), slice(max(0, px - r0), min(W, px + r0 + 1))
        halo[ys, xs] += stamp[:ys.stop - ys.start, :xs.stop - xs.start] * rng.uniform(.5, 1.4)
    rgb += halo[..., None] * np.array([.95, .96, 1.0]) * .40

    # grade: soft shoulder, slight blue lift, keep the black of space black
    rgb = rgb / (1.0 + rgb * .8)
    rgb = np.clip(rgb, 0, 1) ** (1 / 1.08)
    rgb *= np.array([.98, 1.0, 1.06])
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(A / 'sky_d7.jpg', quality=90, optimize=True, progressive=False)
    print('wrote', A / 'sky_d7.jpg', (A / 'sky_d7.jpg').stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
