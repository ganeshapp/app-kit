#!/usr/bin/env python3
"""The single source of truth for app-kit's colours.

Everything else - the Dart theme, the contrast checker, the preview sheet -
reads from here, so a value can never be right in one place and stale in
another.

Two rules the whole system rests on:

1. SURFACES ARE NEAR-NEUTRAL. Every app is a different accent on the SAME
   greys. Tinting the surface is what made the earlier apps look unrelated,
   and in a content app (photos, video, charts) it actively casts a hue over
   the user's own material.

2. NOTHING SHIPS UNVERIFIED. Every pair below is checked against WCAG 2.x
   relative luminance by check_contrast.py. Eyeballing contrast is how a
   sibling app ended up shipping white-on-red at 2.88:1 for six releases.
"""

# --------------------------------------------------------------------- maths

def _luminance(hex_colour):
    h = hex_colour.lstrip('#')
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
              for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(a, b):
    """WCAG contrast ratio between two hex colours."""
    la, lb = _luminance(a), _luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# ------------------------------------------------------------------ neutrals
# Identical in every app. This is the part that makes them look like a family.

DARK = {
    'surface': '#0E0F11',
    'surfaceContainerLowest': '#0A0B0D',
    'surfaceContainerLow': '#16181C',
    'surfaceContainer': '#191B1F',
    'surfaceContainerHigh': '#202329',
    'surfaceContainerHighest': '#2A2E36',
    'onSurface': '#F0F2F6',
    'onSurfaceVariant': '#A9B0BC',
    # A boundary you are meant to perceive (3.07:1), kept distinct from the
    # decorative divider. Collapsing the two - the usual mistake - makes every
    # card edge invisible.
    'outline': '#59616E',
    'outlineVariant': '#2A2E36',
    'error': '#FF6B6B',
    # Near-black, NOT white: white on this red is 2.88:1 and fails AA.
    'onError': '#2A0A0A',
    'scrim': '#000000',
    # Semantic roles that Material has no slot for. Always paired with an
    # icon in the UI - colour alone is not a signal.
    'success': '#4ADE80',
    'warning': '#FBBF24',
}

LIGHT = {
    'surface': '#FFFFFF',
    'surfaceContainerLowest': '#FFFFFF',
    'surfaceContainerLow': '#F7F8FA',
    'surfaceContainer': '#F3F4F7',
    'surfaceContainerHigh': '#ECEEF2',
    'surfaceContainerHighest': '#E1E4EA',
    'onSurface': '#14161A',
    'onSurfaceVariant': '#4A515C',
    'outline': '#8A93A1',
    'outlineVariant': '#D3D8E0',
    'error': '#C62828',
    'onError': '#FFFFFF',
    'scrim': '#000000',
    'success': '#16803C',
    'warning': '#B45309',
}

# ------------------------------------------------------------------- accents
# One per app. Six, spread around the hue wheel so two apps are never mistaken
# for each other in a launcher, and deliberately avoiding the 0-20 degree red
# that `error` owns.
#
# Hues are roughly: amber 38, green 160, teal 174, blue 218, violet 258,
# magenta 291.

ACCENTS = {
    'amber': {
        'hue': 38,
        'dark': {'primary': '#FBBF24', 'onPrimary': '#0E0F11',
                 'primaryContainer': '#5A3F06', 'onPrimaryContainer': '#FFE8A8'},
        'light': {'primary': '#A34A07', 'onPrimary': '#FFFFFF',
                  'primaryContainer': '#FDECC8', 'onPrimaryContainer': '#432A02'},
    },
    'green': {
        'hue': 160,
        'dark': {'primary': '#34D399', 'onPrimary': '#0E0F11',
                 'primaryContainer': '#0B4736', 'onPrimaryContainer': '#B7F3DC'},
        'light': {'primary': '#047857', 'onPrimary': '#FFFFFF',
                  'primaryContainer': '#CFF3E5', 'onPrimaryContainer': '#03372A'},
    },
    'teal': {
        'hue': 174,
        'dark': {'primary': '#2DD4BF', 'onPrimary': '#0E0F11',
                 'primaryContainer': '#0A4741', 'onPrimaryContainer': '#B5F1EA'},
        'light': {'primary': '#0F766E', 'onPrimary': '#FFFFFF',
                  'primaryContainer': '#CCEFEB', 'onPrimaryContainer': '#06322E'},
    },
    'blue': {
        'hue': 218,
        'dark': {'primary': '#4C8DFF', 'onPrimary': '#0E0F11',
                 'primaryContainer': '#17325C', 'onPrimaryContainer': '#DCE8FF'},
        'light': {'primary': '#1D4ED8', 'onPrimary': '#FFFFFF',
                  'primaryContainer': '#D8E4FB', 'onPrimaryContainer': '#0B2A5E'},
    },
    'violet': {
        'hue': 258,
        'dark': {'primary': '#A78BFA', 'onPrimary': '#0E0F11',
                 'primaryContainer': '#3A2A63', 'onPrimaryContainer': '#E7DDFF'},
        'light': {'primary': '#6D28D9', 'onPrimary': '#FFFFFF',
                  'primaryContainer': '#E6DBFB', 'onPrimaryContainer': '#2E1065'},
    },
    'magenta': {
        'hue': 291,
        'dark': {'primary': '#E879F9', 'onPrimary': '#0E0F11',
                 'primaryContainer': '#5B1E63', 'onPrimaryContainer': '#FBD9FF'},
        'light': {'primary': '#A21CAF', 'onPrimary': '#FFFFFF',
                  'primaryContainer': '#F6DBF9', 'onPrimaryContainer': '#450A4C'},
    },
}

# secondary and tertiary are neutral in every app, so the accent is the only
# colour carrying identity. An app that genuinely needs a second hue should say
# so in its own theme rather than changing this.
NEUTRAL_ROLES = {
    'dark': {
        'secondary': '#8E9AAE', 'onSecondary': '#0E0F11',
        'secondaryContainer': '#2A2F38', 'onSecondaryContainer': '#E4E8EF',
        'tertiary': '#B7C2D4', 'onTertiary': '#0E0F11',
    },
    'light': {
        'secondary': '#4A5464', 'onSecondary': '#FFFFFF',
        'secondaryContainer': '#E2E6EC', 'onSecondaryContainer': '#1E242D',
        'tertiary': '#3F4855', 'onTertiary': '#FFFFFF',
    },
}


def scheme(accent, mode):
    """The full colour set for one accent in one mode, as a flat dict."""
    if accent not in ACCENTS:
        raise KeyError(f"unknown accent {accent!r}; pick one of "
                       f"{', '.join(sorted(ACCENTS))}")
    base = dict(DARK if mode == 'dark' else LIGHT)
    base.update(NEUTRAL_ROLES[mode])
    base.update(ACCENTS[accent][mode])
    return base


# Pairs that must hold for every accent, in both modes.
# (foreground, background, minimum ratio, what it is)
REQUIRED_PAIRS = [
    ('onSurface', 'surface', 4.5, 'body text'),
    ('onSurface', 'surfaceContainer', 4.5, 'text on a card'),
    ('onSurface', 'surfaceContainerHigh', 4.5, 'text on a sheet'),
    ('onSurfaceVariant', 'surface', 4.5, 'secondary text'),
    ('onSurfaceVariant', 'surfaceContainer', 4.5, 'secondary text on a card'),
    ('onSurfaceVariant', 'surfaceContainerHighest', 4.5, 'secondary text, raised'),
    ('onPrimary', 'primary', 4.5, 'label on a filled button'),
    ('onSecondary', 'secondary', 4.5, 'label on a secondary fill'),
    ('onTertiary', 'tertiary', 4.5, 'label on a tertiary fill'),
    ('onError', 'error', 4.5, 'label on an error fill'),
    ('onPrimaryContainer', 'primaryContainer', 4.5, 'text in a primary container'),
    ('onSecondaryContainer', 'secondaryContainer', 4.5, 'text in a secondary container'),
    ('primary', 'surface', 4.5, 'accent text / links'),
    ('primary', 'surfaceContainer', 4.5, 'accent text on a card'),
    ('error', 'surface', 4.5, 'error text'),
    ('success', 'surface', 4.5, 'success text'),
    ('warning', 'surface', 4.5, 'warning text'),
    # Non-text: a boundary only has to be perceivable, not readable.
    ('outline', 'surface', 3.0, 'card and input borders'),
]
