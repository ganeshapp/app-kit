#!/usr/bin/env python3
"""Geometric lowercase letterforms on the app-kit 1024 grid.

Every app's mark is the lowercase initial of its name with one geometric idea
punched through it. These are the letters, drawn from four primitives - ring,
stem, arch, bar - so every mark in the family shares a stroke weight, an
x-height and a bowl radius no matter which letter it starts with.

Deliberately NOT a font. Converting a glyph needs fontTools, which is not
installed, and rendering `<text>` through rsvg depends on the font being
present on whatever machine builds the icons. Geometry is reproducible
everywhere and is the right register for an icon anyway.

Coordinates, all on a 1024 grid:

    y = 200   ascender top
    y = 360   x-height top
    y = 560   ring centre
    y = 760   baseline
    y = 900   descender bottom

The ring is r=200 outer, so the x-height is exactly one bowl.
"""
import math

GRID = 1024.0
STROKE = 84.0          # stroke weight for every letter in the family
RING_R = 200.0         # outer radius of a bowl
CENTRE = 512.0

ASCENDER = 200.0
XHEIGHT = 360.0
MIDLINE = 560.0
BASELINE = 760.0
DESCENDER = 900.0

# The letters below are drawn around a bowl at this x so a mark reads centred
# once its counter is punched out. Individual letters nudge it.
BOWL_X = 470.0

_MID = RING_R - STROKE / 2      # centreline radius of a ring


def _f(v):
    return f"{v:.2f}"


def _ring(cx, cy, colour):
    return (f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(_MID)}" fill="none" '
            f'stroke="{colour}" stroke-width="{_f(STROKE)}"/>')


def _line(x1, y1, x2, y2, colour):
    return (f'<path fill="none" stroke="{colour}" stroke-width="{_f(STROKE)}" '
            f'stroke-linecap="round" d="M {_f(x1)},{_f(y1)} '
            f'L {_f(x2)},{_f(y2)}"/>')


def _path(d, colour, cap='round'):
    return (f'<path fill="none" stroke="{colour}" stroke-width="{_f(STROKE)}" '
            f'stroke-linecap="{cap}" stroke-linejoin="round" d="{d}"/>')


def _dot(cx, cy, colour, r=None):
    return (f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r or STROKE / 2)}" '
            f'fill="{colour}"/>')


# --------------------------------------------------------------------------
# Each builder returns (svg_body, counter_centre) where counter_centre is where
# the punched-through motif goes - the enclosed space of the letter, which is
# what makes the mark feel like one idea rather than a letter with a badge.
# --------------------------------------------------------------------------

def _o(c):
    return _ring(CENTRE, MIDLINE, c), (CENTRE, MIDLINE)


def _a(c):
    x = BOWL_X + _MID
    return "\n".join([
        _ring(BOWL_X, MIDLINE, c),
        _line(x, MIDLINE - _MID, x, BASELINE, c),
    ]), (BOWL_X, MIDLINE)


def _b(c):
    x = BOWL_X - _MID
    return "\n".join([
        _line(x, ASCENDER, x, MIDLINE, c),
        _ring(BOWL_X, MIDLINE, c),
    ]), (BOWL_X, MIDLINE)


def _d(c):
    x = BOWL_X + _MID
    return "\n".join([
        _ring(BOWL_X, MIDLINE, c),
        _line(x, ASCENDER, x, MIDLINE, c),
    ]), (BOWL_X, MIDLINE)


def _p(c):
    x = BOWL_X - _MID
    return "\n".join([
        _ring(BOWL_X, MIDLINE, c),
        _line(x, MIDLINE, x, DESCENDER, c),
    ]), (BOWL_X, MIDLINE)


def _q(c):
    x = BOWL_X + _MID
    return "\n".join([
        _ring(BOWL_X, MIDLINE, c),
        _line(x, MIDLINE, x, DESCENDER, c),
    ]), (BOWL_X, MIDLINE)


def _g(c):
    """The glickr g: bowl, stem, and a descender that hooks left to a cut
    terminal. A round cap trailing into space reads unfinished."""
    x = BOWL_X + _MID
    return "\n".join([
        _ring(BOWL_X, MIDLINE, c),
        _path(f'M {_f(x)},{_f(MIDLINE)} L {_f(x)},{_f(BASELINE + 70)} '
              f'C {_f(x)},{_f(BASELINE + 190)} {_f(BOWL_X - 300)},{_f(BASELINE + 210)} '
              f'{_f(BOWL_X - 400)},{_f(BASELINE + 130)}', c),
    ]), (BOWL_X, MIDLINE)


def _c(c):
    """An open ring. The gap faces right, as it does in type."""
    start = 40
    end = 320
    p0 = (CENTRE + _MID * math.cos(math.radians(start)),
          MIDLINE + _MID * math.sin(math.radians(start)))
    p1 = (CENTRE + _MID * math.cos(math.radians(end)),
          MIDLINE + _MID * math.sin(math.radians(end)))
    return _path(f'M {_f(p0[0])},{_f(p0[1])} A {_f(_MID)},{_f(_MID)} 0 1,1 '
                 f'{_f(p1[0])},{_f(p1[1])}', c), (CENTRE, MIDLINE)


def _e(c):
    """Ring with a crossbar, opened at the lower right.

    The gap sits between 10 and 65 degrees (y-down, so below-right), and the
    bar's right end lands at 0 degrees - inside the ring, not inside the gap -
    which is what makes the bar look attached rather than floating.
    """
    p0 = (CENTRE + _MID * math.cos(math.radians(65)),
          MIDLINE + _MID * math.sin(math.radians(65)))
    p1 = (CENTRE + _MID * math.cos(math.radians(10)),
          MIDLINE + _MID * math.sin(math.radians(10)))
    return "\n".join([
        # sweep=1 - the two flags choose between two possible circles through
        # these endpoints, and sweep=0 picks the one NOT centred on the bowl,
        # which bulges the arc the wrong way.
        _path(f'M {_f(p0[0])},{_f(p0[1])} A {_f(_MID)},{_f(_MID)} 0 1,1 '
              f'{_f(p1[0])},{_f(p1[1])}', c),
        _line(CENTRE - _MID, MIDLINE, CENTRE + _MID, MIDLINE, c),
    ]), (CENTRE, MIDLINE - 66)


def _n(c):
    left = CENTRE - _MID
    right = CENTRE + _MID
    return "\n".join([
        _line(left, XHEIGHT, left, BASELINE, c),
        _path(f'M {_f(left)},{_f(MIDLINE)} A {_f(_MID)},{_f(_MID)} 0 0,1 '
              f'{_f(right)},{_f(MIDLINE)} L {_f(right)},{_f(BASELINE)}', c),
    ]), (CENTRE, MIDLINE + 40)


def _u(c):
    left = CENTRE - _MID
    right = CENTRE + _MID
    return "\n".join([
        _path(f'M {_f(left)},{_f(XHEIGHT)} L {_f(left)},{_f(MIDLINE)} '
              f'A {_f(_MID)},{_f(_MID)} 0 0,0 {_f(right)},{_f(MIDLINE)} '
              f'L {_f(right)},{_f(XHEIGHT)}', c),
        _line(right, MIDLINE, right, BASELINE, c),
    ]), (CENTRE, MIDLINE - 40)


def _h(c):
    left = CENTRE - _MID
    right = CENTRE + _MID
    return "\n".join([
        _line(left, ASCENDER, left, BASELINE, c),
        _path(f'M {_f(left)},{_f(MIDLINE)} A {_f(_MID)},{_f(_MID)} 0 0,1 '
              f'{_f(right)},{_f(MIDLINE)} L {_f(right)},{_f(BASELINE)}', c),
    ]), (CENTRE, MIDLINE + 40)


def _r(c):
    left = CENTRE - _MID
    return "\n".join([
        _line(left, XHEIGHT, left, BASELINE, c),
        _path(f'M {_f(left)},{_f(MIDLINE)} A {_f(_MID)},{_f(_MID)} 0 0,1 '
              f'{_f(CENTRE + _MID)},{_f(MIDLINE)}', c),
    ]), (CENTRE, MIDLINE + 60)


def _m(c):
    r = _MID / 2
    left = CENTRE - _MID
    mid = CENTRE
    right = CENTRE + _MID
    return "\n".join([
        _line(left, XHEIGHT, left, BASELINE, c),
        _path(f'M {_f(left)},{_f(XHEIGHT + r)} A {_f(r)},{_f(r)} 0 0,1 '
              f'{_f(mid)},{_f(XHEIGHT + r)} L {_f(mid)},{_f(BASELINE)}', c),
        _path(f'M {_f(mid)},{_f(XHEIGHT + r)} A {_f(r)},{_f(r)} 0 0,1 '
              f'{_f(right)},{_f(XHEIGHT + r)} L {_f(right)},{_f(BASELINE)}', c),
    ]), (CENTRE, MIDLINE + 60)


def _i(c):
    return "\n".join([
        _dot(CENTRE, XHEIGHT - 110, c, r=STROKE / 2),
        _line(CENTRE, XHEIGHT, CENTRE, BASELINE, c),
    ]), (CENTRE, MIDLINE + 40)


def _j(c):
    x = CENTRE + 60
    return "\n".join([
        _dot(x, XHEIGHT - 110, c, r=STROKE / 2),
        _path(f'M {_f(x)},{_f(XHEIGHT)} L {_f(x)},{_f(BASELINE + 60)} '
              f'C {_f(x)},{_f(BASELINE + 180)} {_f(x - 200)},{_f(BASELINE + 200)} '
              f'{_f(x - 290)},{_f(BASELINE + 120)}', c),
    ]), (CENTRE, MIDLINE + 40)


def _l(c):
    return _line(CENTRE, ASCENDER, CENTRE, BASELINE, c), (CENTRE, MIDLINE)


def _t(c):
    return "\n".join([
        _line(CENTRE, ASCENDER + 40, CENTRE, BASELINE, c),
        _line(CENTRE - 150, XHEIGHT, CENTRE + 150, XHEIGHT, c),
    ]), (CENTRE, MIDLINE + 60)


def _k(c):
    left = CENTRE - _MID
    return "\n".join([
        _line(left, ASCENDER, left, BASELINE, c),
        _line(CENTRE + _MID, XHEIGHT, left, MIDLINE + 40, c),
        _line(left + 60, MIDLINE - 20, CENTRE + _MID, BASELINE, c),
    ]), (CENTRE + 40, MIDLINE)


def _v(c):
    return _path(f'M {_f(CENTRE - _MID)},{_f(XHEIGHT)} '
                 f'L {_f(CENTRE)},{_f(BASELINE)} '
                 f'L {_f(CENTRE + _MID)},{_f(XHEIGHT)}', c), (CENTRE, MIDLINE - 20)


def _w(c):
    q = _MID / 2
    return _path(f'M {_f(CENTRE - _MID)},{_f(XHEIGHT)} '
                 f'L {_f(CENTRE - q)},{_f(BASELINE)} '
                 f'L {_f(CENTRE)},{_f(MIDLINE)} '
                 f'L {_f(CENTRE + q)},{_f(BASELINE)} '
                 f'L {_f(CENTRE + _MID)},{_f(XHEIGHT)}', c), (CENTRE, MIDLINE - 40)


def _x(c):
    return "\n".join([
        _line(CENTRE - _MID, XHEIGHT, CENTRE + _MID, BASELINE, c),
        _line(CENTRE + _MID, XHEIGHT, CENTRE - _MID, BASELINE, c),
    ]), (CENTRE, MIDLINE)


def _y(c):
    return "\n".join([
        _line(CENTRE - _MID, XHEIGHT, CENTRE + 30, BASELINE, c),
        _path(f'M {_f(CENTRE + _MID)},{_f(XHEIGHT)} '
              f'L {_f(CENTRE - _MID + 40)},{_f(DESCENDER)}', c),
    ]), (CENTRE, MIDLINE - 20)


def _z(c):
    return _path(f'M {_f(CENTRE - _MID)},{_f(XHEIGHT)} '
                 f'L {_f(CENTRE + _MID)},{_f(XHEIGHT)} '
                 f'L {_f(CENTRE - _MID)},{_f(BASELINE)} '
                 f'L {_f(CENTRE + _MID)},{_f(BASELINE)}', c, cap='square'), \
        (CENTRE, MIDLINE)


def _s(c):
    r = _MID / 2
    return _path(f'M {_f(CENTRE + _MID)},{_f(XHEIGHT + r * 0.6)} '
                 f'A {_f(r)},{_f(r)} 0 1,0 {_f(CENTRE - r * 0.2)},{_f(MIDLINE)} '
                 f'A {_f(r)},{_f(r)} 0 1,1 {_f(CENTRE - _MID)},'
                 f'{_f(BASELINE - r * 0.6)}', c), (CENTRE, MIDLINE)


def _letter_f(c):
    x = CENTRE + 40
    return "\n".join([
        _path(f'M {_f(x)},{_f(BASELINE)} L {_f(x)},{_f(ASCENDER + 120)} '
              f'A 120,120 0 0,1 {_f(x + 200)},{_f(ASCENDER + 60)}', c),
        _line(x - 160, XHEIGHT, x + 160, XHEIGHT, c),
    ]), (CENTRE, MIDLINE + 60)

LETTERS = {
    'a': _a, 'b': _b, 'c': _c, 'd': _d, 'e': _e, 'f': _letter_f, 'g': _g,
    'h': _h, 'i': _i, 'j': _j, 'k': _k, 'l': _l, 'm': _m, 'n': _n, 'o': _o,
    'p': _p, 'q': _q, 'r': _r, 's': _s, 't': _t, 'u': _u, 'v': _v, 'w': _w,
    'x': _x, 'y': _y, 'z': _z,
}

# Letters with a genuine enclosed counter, where a punched-through motif sits
# inside the letter rather than beside it. These make the strongest marks - the
# glickr `g` is one - so prefer an app name starting with one where you have
# the choice.
CLOSED_COUNTER = set('abdegopq')


def letter(ch, colour):
    """(svg_body, (counter_x, counter_y)) for one lowercase letter."""
    ch = ch.lower()
    if ch not in LETTERS:
        raise KeyError(f"no letterform for {ch!r}")
    return LETTERS[ch](colour)
