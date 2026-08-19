#!/usr/bin/env python3
"""Render the reference sheets: the six accents, and the letterform grammar.

    python3 tool/gen_preview.py

Writes SVGs to preview/ and, when rsvg-convert is available, PNGs beside them.
These are what you look at when picking an accent for a new app, so they are
committed rather than generated on demand.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import letterforms as lf                                    # noqa: E402
from gen_brand import MOTIFS, build                          # noqa: E402
from palette import ACCENTS, contrast, scheme                # noqa: E402

OUT = 'preview'
MONO = 'ui-monospace, SFMono-Regular, Menlo, monospace'
SANS = 'system-ui, -apple-system, Helvetica, sans-serif'


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def swatch_sheet(mode):
    """One card per accent, showing the surfaces it sits on and the accent
    doing the three jobs it actually has: a filled button, a link, a chip."""
    s0 = scheme('blue', mode)
    surface, card = s0['surface'], s0['surfaceContainer']
    on_surface, on_variant = s0['onSurface'], s0['onSurfaceVariant']
    outline = s0['outline']

    cw, ch, gap, pad = 300, 232, 22, 34
    cols, rows = 3, 2
    w = pad * 2 + cols * cw + (cols - 1) * gap
    h = pad * 2 + 96 + rows * ch + (rows - 1) * gap

    out = [f'<rect width="{w}" height="{h}" fill="{surface}"/>']
    out.append(f'<text x="{pad}" y="{pad + 34}" font-family="{SANS}" '
               f'font-size="26" font-weight="600" fill="{on_surface}">'
               f'app-kit accents &#183; {mode}</text>')
    out.append(f'<text x="{pad}" y="{pad + 62}" font-family="{SANS}" '
               f'font-size="14" fill="{on_variant}">Same neutral surfaces '
               f'everywhere. One accent per app.</text>')

    for i, name in enumerate(sorted(ACCENTS)):
        sc = scheme(name, mode)
        col, row = i % cols, i // cols
        x = pad + col * (cw + gap)
        y = pad + 96 + row * (ch + gap)
        p, on_p = sc['primary'], sc['onPrimary']
        pc, on_pc = sc['primaryContainer'], sc['onPrimaryContainer']

        out.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="16" '
                   f'fill="{card}" stroke="{outline}" stroke-opacity="0.5"/>')
        out.append(f'<text x="{x + 20}" y="{y + 34}" font-family="{SANS}" '
                   f'font-size="17" font-weight="600" fill="{on_surface}">'
                   f'{name}</text>')
        out.append(f'<text x="{x + cw - 20}" y="{y + 34}" text-anchor="end" '
                   f'font-family="{MONO}" font-size="12" fill="{on_variant}">'
                   f'{p}</text>')
        # filled button
        out.append(f'<rect x="{x + 20}" y="{y + 52}" width="{cw - 40}" '
                   f'height="44" rx="12" fill="{p}"/>')
        out.append(f'<text x="{x + cw / 2}" y="{y + 80}" text-anchor="middle" '
                   f'font-family="{SANS}" font-size="15" font-weight="600" '
                   f'fill="{on_p}">Primary action</text>')
        # container chip + link
        out.append(f'<rect x="{x + 20}" y="{y + 108}" width="{cw - 40}" '
                   f'height="40" rx="10" fill="{pc}"/>')
        out.append(f'<text x="{x + 34}" y="{y + 133}" font-family="{SANS}" '
                   f'font-size="13" fill="{on_pc}">Container &#183; '
                   f'{contrast(on_pc, pc):.1f}:1</text>')
        out.append(f'<text x="{x + 20}" y="{y + 176}" font-family="{SANS}" '
                   f'font-size="14" fill="{p}">Accent text on a card</text>')
        out.append(f'<text x="{x + 20}" y="{y + 204}" font-family="{MONO}" '
                   f'font-size="11" fill="{on_variant}">'
                   f'on surface {contrast(p, surface):.2f}:1 &#183; '
                   f'label {contrast(on_p, p):.2f}:1</text>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" '
            f'height="{h}" viewBox="0 0 {w} {h}">\n' + "\n".join(out) +
            '\n</svg>\n')


def alphabet_sheet():
    """Every letterform on the shared grid, so the family resemblance is
    visible before anyone picks a name."""
    sc = scheme('blue', 'dark')
    cell, cols, pad = 118, 9, 30
    letters = sorted(lf.LETTERS)
    rows = (len(letters) + cols - 1) // cols
    w = pad * 2 + cols * cell
    h = pad * 2 + 70 + rows * cell

    out = [f'<rect width="{w}" height="{h}" fill="{sc["surface"]}"/>']
    out.append(f'<text x="{pad}" y="{pad + 30}" font-family="{SANS}" '
               f'font-size="24" font-weight="600" fill="{sc["onSurface"]}">'
               f'Letterforms</text>')
    out.append(f'<text x="{pad}" y="{pad + 56}" font-family="{SANS}" '
               f'font-size="13" fill="{sc["onSurfaceVariant"]}">One grid, one '
               f'stroke weight, one bowl radius. Letters with a closed counter '
               f'(a b d e g o p q) take a motif best.</text>')

    scale = (cell - 26) / 1024.0
    for i, ch in enumerate(letters):
        col, row = i % cols, i // cols
        x = pad + col * cell
        y = pad + 70 + row * cell
        closed = ch in lf.CLOSED_COUNTER
        colour = sc['primary'] if closed else sc['onSurfaceVariant']
        body, _ = lf.letter(ch, colour)
        out.append(f'<g transform="translate({x + 13},{y}) scale({scale:.5f})">'
                   f'{body}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" '
            f'height="{h}" viewBox="0 0 {w} {h}">\n' + "\n".join(out) +
            '\n</svg>\n')


def motif_sheet():
    """The same letter with each motif, and each motif in its own accent, so
    the grammar reads as a system rather than six unrelated icons."""
    sc = scheme('blue', 'dark')
    names = [m for m in sorted(MOTIFS) if m != 'none']
    accents = sorted(ACCENTS)
    cell, pad = 168, 30
    cols = len(names)
    w = pad * 2 + cols * cell
    h = pad * 2 + 74 + cell + 34

    out = [f'<rect width="{w}" height="{h}" fill="{sc["surface"]}"/>']
    out.append(f'<text x="{pad}" y="{pad + 30}" font-family="{SANS}" '
               f'font-size="24" font-weight="600" fill="{sc["onSurface"]}">'
               f'Marks</text>')
    out.append(f'<text x="{pad}" y="{pad + 56}" font-family="{SANS}" '
               f'font-size="13" fill="{sc["onSurfaceVariant"]}">Lowercase '
               f'initial, one idea punched through the counter. Shown with a '
               f'different letter and accent each, as separate apps would be.'
               f'</text>')

    demo = ['g', 'd', 'b', 'p', 'a', 'o']
    scale = (cell - 30) / 1024.0
    for i, motif in enumerate(names):
        x = pad + i * cell
        y = pad + 74
        accent = accents[i % len(accents)]
        letter = demo[i % len(demo)]
        body, _, ink = build(letter, accent, motif)
        out.append(f'<rect x="{x + 8}" y="{y}" width="{cell - 16}" '
                   f'height="{cell - 16}" rx="30" fill="{ink}" '
                   f'stroke="{sc["outline"]}" stroke-opacity="0.5"/>')
        out.append(f'<g transform="translate({x + 15},{y + 7}) '
                   f'scale({scale:.5f})">{body}</g>')
        out.append(f'<text x="{x + cell / 2}" y="{y + cell + 12}" '
                   f'text-anchor="middle" font-family="{MONO}" font-size="11" '
                   f'fill="{sc["onSurfaceVariant"]}">{motif} &#183; {accent}'
                   f'</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" '
            f'height="{h}" viewBox="0 0 {w} {h}">\n' + "\n".join(out) +
            '\n</svg>\n')


def main():
    os.makedirs(OUT, exist_ok=True)
    sheets = {
        'accents-dark.svg': swatch_sheet('dark'),
        'accents-light.svg': swatch_sheet('light'),
        'letterforms.svg': alphabet_sheet(),
        'marks.svg': motif_sheet(),
    }
    have_rsvg = subprocess.run(['which', 'rsvg-convert'],
                               capture_output=True).returncode == 0
    for name, body in sheets.items():
        path = os.path.join(OUT, name)
        with open(path, 'w') as fh:
            fh.write(body)
        print(path)
        if have_rsvg:
            png = path[:-4] + '.png'
            subprocess.run(['rsvg-convert', '-a', path, '-o', png], check=True)
            print(png)
    if not have_rsvg:
        print('\nrsvg-convert not found - SVGs only. brew install librsvg')


if __name__ == '__main__':
    main()
