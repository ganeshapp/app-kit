#!/usr/bin/env python3
"""Generate an app's mark and all its Android icon layers.

    python3 tool/gen_brand.py --letter g --accent blue --motif shutter \
        --out ../glickr/brand

Produces four SVGs, which tool/raster_brand.sh turns into PNGs:

    <name>_icon.svg         full-bleed launcher icon, opaque background
    <name>_foreground.svg   adaptive foreground, transparent, safe-zone inset
    <name>_monochrome.svg   Android 13+ themed icon, alpha-only
    <name>_mark.svg         in-app mark, transparent, counter punched through

THE GRAMMAR, which every app in the family follows:

  * lowercase letterform of the app's initial
  * ONE geometric idea punched through its counter - not placed beside it
  * the shared 1024 grid, stroke weight and bowl radius from letterforms.py
  * 0.72 adaptive-icon inset
  * flat, two or three colours, no gradients

The motif is the only place an app says what it does. Keep it to one idea: a
shutter for a photo app, a waveform for audio, a grid for data. If it needs two
ideas it is not an icon yet.
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import letterforms as lf                                        # noqa: E402
from palette import ACCENTS, DARK, LIGHT                        # noqa: E402

# The launcher may crop everything outside the central 66dp of a 108dp canvas.
# On a 1024 foreground that is a radius of 1024*66/108/2 = 312.9px. 0.72 keeps
# a full letterform with descender comfortably inside it.
FG_SCALE = 0.72


def f(v):
    return f"{v:.2f}"


def pol(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


# ----------------------------------------------------------------- motifs
# Each returns SVG drawn around (cx, cy) at roughly radius r, in `colours`.
# Add to this list rather than inventing a one-off shape per app - that is
# what keeps the family recognisable.

def motif_shutter(cx, cy, r, colours, opening):
    """Six-blade camera aperture around a hexagonal opening. Photo, capture."""
    blades = []
    r_open = r * 0.42
    skew, gap = 26.0, 3.5
    for k in range(6):
        a0, a1 = -90 + 60 * k, -90 + 60 * k + 60
        v0, v1 = pol(cx, cy, r_open, a0), pol(cx, cy, r_open, a1)
        o0 = pol(cx, cy, r, a0 + skew + gap)
        o1 = pol(cx, cy, r, a1 + skew - gap)
        blades.append(
            f'<path fill="{colours[k % len(colours)]}" d="'
            f'M {f(v0[0])},{f(v0[1])} L {f(v1[0])},{f(v1[1])} '
            f'L {f(o1[0])},{f(o1[1])} '
            f'A {f(r)},{f(r)} 0 0,0 {f(o0[0])},{f(o0[1])} Z"/>')
    pts = " ".join(f"{f(x)},{f(y)}" for x, y in
                   (pol(cx, cy, r_open, -90 + 60 * k) for k in range(6)))
    blades.append(f'<polygon points="{pts}" fill="{opening}"/>')
    return "\n".join(blades)


def motif_hex(cx, cy, r, colours, opening):
    """A single hexagon. Git objects, nodes, anything addressed by hash."""
    pts = " ".join(f"{f(x)},{f(y)}" for x, y in
                   (pol(cx, cy, r, -90 + 60 * k) for k in range(6)))
    return f'<polygon points="{pts}" fill="{colours[0]}"/>'


def motif_grid(cx, cy, r, colours, opening):
    """Four squares. Data, tables, tiles."""
    s = r * 0.62
    g = r * 0.14
    out = []
    for i, (dx, dy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        x = cx + dx * (s / 2 + g / 2) - s / 2
        y = cy + dy * (s / 2 + g / 2) - s / 2
        out.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(s)}" '
                   f'height="{f(s)}" rx="{f(s * 0.22)}" '
                   f'fill="{colours[i % len(colours)]}"/>')
    return "\n".join(out)


def motif_branch(cx, cy, r, colours, opening):
    """A commit graph: a spine, a branch, three nodes. Versioning, history."""
    w = r * 0.30
    x = cx - r * 0.34
    return "\n".join([
        f'<path fill="none" stroke="{colours[0]}" stroke-width="{f(w)}" '
        f'stroke-linecap="round" stroke-linejoin="round" d="'
        f'M {f(x)},{f(cy - r * 0.62)} L {f(x)},{f(cy + r * 0.62)} '
        f'M {f(x)},{f(cy + r * 0.08)} '
        f'C {f(x + r * 0.6)},{f(cy + r * 0.08)} {f(cx + r * 0.62)},'
        f'{f(cy + r * 0.08)} {f(cx + r * 0.62)},{f(cy - r * 0.34)}"/>',
        f'<circle cx="{f(x)}" cy="{f(cy - r * 0.62)}" r="{f(w * 0.72)}" '
        f'fill="{colours[-1]}"/>',
        f'<circle cx="{f(cx + r * 0.62)}" cy="{f(cy - r * 0.34)}" '
        f'r="{f(w * 0.72)}" fill="{colours[-1]}"/>',
    ])


def motif_wave(cx, cy, r, colours, opening):
    """Five bars of a waveform. Audio, activity, time series."""
    heights = [0.44, 0.82, 1.0, 0.66, 0.34]
    bw = r * 0.20
    gap = r * 0.12
    total = len(heights) * bw + (len(heights) - 1) * gap
    x = cx - total / 2
    out = []
    for i, h in enumerate(heights):
        bh = r * 1.05 * h
        out.append(f'<rect x="{f(x)}" y="{f(cy - bh / 2)}" width="{f(bw)}" '
                   f'height="{f(bh)}" rx="{f(bw / 2)}" '
                   f'fill="{colours[i % len(colours)]}"/>')
        x += bw + gap
    return "\n".join(out)


def motif_ring(cx, cy, r, colours, opening):
    """A concentric ring. Focus, target, a single thing."""
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * 0.72)}" fill="none" '
            f'stroke="{colours[0]}" stroke-width="{f(r * 0.36)}"/>')


MOTIFS = {
    'shutter': motif_shutter,
    'hex': motif_hex,
    'grid': motif_grid,
    'branch': motif_branch,
    'wave': motif_wave,
    'ring': motif_ring,
    'none': lambda *a: '',
}


# ------------------------------------------------------------------- output

def doc(body, bg=None, defs=''):
    rect = f'<rect width="1024" height="1024" fill="{bg}"/>' if bg else ''
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" '
            f'width="1024" height="1024">\n{defs}{rect}\n{body}\n</svg>\n')


def scaled(body, scale):
    return (f'<g transform="translate(512,512) scale({scale}) '
            f'translate(-512,-512)">\n{body}\n</g>')


def build(letter_ch, accent, motif_name, mode='dark'):
    acc = ACCENTS[accent][mode]
    neutral = DARK if mode == 'dark' else LIGHT
    ink = neutral['surface']
    ring_colour = acc['primary']
    blade_colours = (neutral['onSurfaceVariant'], neutral['surfaceContainerHighest']
                     if mode == 'light' else '#E6E9EF')

    glyph, (cx, cy) = lf.letter(letter_ch, ring_colour)
    counter_r = lf.RING_R - lf.STROKE - 22
    motif = MOTIFS[motif_name](cx, cy, counter_r, blade_colours, ink)
    return glyph + ("\n" + motif if motif else ""), (cx, cy), ink


def counter_mask(cx, cy, r_open):
    pts = " ".join(f"{f(x)},{f(y)}" for x, y in
                   (pol(cx, cy, r_open, -90 + 60 * k) for k in range(6)))
    return ('<defs>\n  <mask id="counter" maskUnits="userSpaceOnUse" x="0" '
            'y="0" width="1024" height="1024">\n'
            '    <rect width="1024" height="1024" fill="#FFFFFF"/>\n'
            f'    <polygon points="{pts}" fill="#000000"/>\n'
            '  </mask>\n</defs>\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--letter', required=True,
                    help="the app's lowercase initial")
    ap.add_argument('--accent', required=True, choices=sorted(ACCENTS))
    ap.add_argument('--motif', default='hex', choices=sorted(MOTIFS),
                    help='the one idea punched through the counter')
    ap.add_argument('--name', default=None, help='file prefix (default: letter)')
    ap.add_argument('--out', default='brand', help='output directory')
    args = ap.parse_args()

    name = args.name or args.letter.lower()
    os.makedirs(args.out, exist_ok=True)

    body, (cx, cy), ink = build(args.letter, args.accent, args.motif)
    counter_r = (lf.RING_R - lf.STROKE - 22) * 0.42

    mono_glyph, _, _ = build(args.letter, args.accent, args.motif)
    mono = mono_glyph
    for colour in {ACCENTS[args.accent]['dark']['primary'],
                   DARK['onSurfaceVariant'], '#E6E9EF'}:
        mono = mono.replace(colour, '#FFFFFF')
    mono = mono.replace(ink, '#000000')

    files = {
        f'{name}_icon.svg': doc(body, bg=ink),
        f'{name}_foreground.svg': doc(scaled(body, FG_SCALE)),
        f'{name}_mark.svg': doc(f'<g mask="url(#counter)">\n{body}\n</g>',
                                defs=counter_mask(cx, cy, counter_r)),
        # Recoloured wholesale by Android, which reads only alpha - so the
        # counter must be genuinely transparent. Painting it black would leave
        # it opaque and the motif would fill in.
        f'{name}_monochrome.svg': doc(
            '<rect width="1024" height="1024" fill="#FFFFFF" '
            'mask="url(#mono)"/>',
            defs=('<defs>\n  <mask id="mono" maskUnits="userSpaceOnUse" x="0" '
                  'y="0" width="1024" height="1024">\n'
                  '    <rect width="1024" height="1024" fill="#000000"/>\n'
                  f'    {scaled(mono, FG_SCALE)}\n'
                  '  </mask>\n</defs>\n')),
    }
    for filename, content in files.items():
        path = os.path.join(args.out, filename)
        with open(path, 'w') as fh:
            fh.write(content)
        print(path)


if __name__ == '__main__':
    main()
