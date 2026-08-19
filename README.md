<div align="center">

# app-kit

**One look. Six accents. Nothing decided twice.**

</div>

---

A starting point for new apps, so that design decisions get made once instead of
once per project.

The problem it solves is not that the existing apps look bad — it is that they
look *unrelated*, and that every new one costs a round of "what colour should
this be" before any code gets written. Both go away if there is a default.

The evidence that a default is all it takes: FTP4 and sub3 independently landed
on the identical Tailwind slate palette, with no coordination, purely because
they inherited the same defaults. The apps that drifted are the ones where a
palette was picked from scratch.

## What is fixed, and what is free

The point is family resemblance, not uniformity. Google's apps do not share a
logo; they share a construction.

**Fixed** — identical in every app, and where most of the value is:

- Near-neutral surfaces. Chrome sits next to the user's own content, so a tinted
  surface casts its hue over their photos, charts and video. This is also just
  correct, independent of branding.
- The `ColorScheme` shape and semantic-role discipline: `outline` is a
  perceivable boundary, `outlineVariant` is a decorative divider, and they are
  never the same value.
- Type scale, spacing, radii, motion durations, and a `context.motion()` helper
  so "remove animations" genuinely removes them.
- Component shapes: cards, inputs, buttons, sheets, snackbars.
- **Contrast is computed, never eyeballed.**

**Free** — chosen per app:

- The accent, from the six below.
- Light-first or dark-first.
- The mark's central idea.

**Concept apps opt out of the colour.** A poker app is green because poker is
green; a domain with a convention should follow it. Keep everything else — the
type scale, the component shapes, the contrast checking — and just set your own
accent. For those, skip this repo and build directly.

## The six accents

Spread around the hue wheel so no two apps are confused in a launcher, and
deliberately avoiding the red that `error` owns. Every pair below is verified at
WCAG AA or better in both modes — 216 checks, all green.

![accents, dark](preview/accents-dark.png)
![accents, light](preview/accents-light.png)

| | dark | light | suits |
|---|---|---|---|
| **amber** | `#FBBF24` | `#A34A07` | warm, analogue, time and money |
| **green** | `#34D399` | `#047857` | health, growth, "go" |
| **teal** | `#2DD4BF` | `#0F766E` | utility, calm, tools |
| **blue** | `#4C8DFF` | `#1D4ED8` | default; developer-facing things |
| **violet** | `#A78BFA` | `#6D28D9` | creative, editorial |
| **magenta** | `#E879F9` | `#A21CAF` | social, playful, media |

The "suits" column is a nudge, not a rule. The real constraint is only that two
apps you use daily shouldn't share one.

## The logo grammar

> lowercase initial · one geometric idea punched **through** its counter · the
> shared 1024 grid · 0.72 adaptive-icon inset · flat, 2–3 colours, no gradients

![marks](preview/marks.png)

The motif is the only place a mark says what the app *does*. Keep it to one
idea — a shutter for photos, a waveform for audio, a grid for data. If it needs
two ideas, it isn't an icon yet.

Punched *through* the counter matters. A letter with a badge beside it reads as
two things; a letter with a hole in it reads as one.

Letters are geometry, not a font, so they rasterise identically on any machine
with no font installed:

![letterforms](preview/letterforms.png)

Letters with a closed counter — **a b d e g o p q** — take a motif best, since
there is an enclosed space to punch. Everything else works, but the motif has to
sit in the letter's open space instead.

## Using it

**Starting an app:** clone this repo, say the accent, and go.

```bash
gh repo create ganeshapp/<app> --private --clone
cp -r app-kit/template/lib/core/theme <app>/lib/core/
cp -r app-kit/tool <app>/tool
```

Then set one line in `lib/core/theme/app_theme.dart`:

```dart
static const AppAccent accent = AppAccent.teal;
```

**Making the mark:**

```bash
python3 tool/gen_brand.py --letter s --accent teal --motif wave \
  --name sub3 --out brand
./tool/raster_brand.sh brand/sub3_icon.svg brand/sub3_foreground.svg assets/brand
dart run flutter_launcher_icons
```

**Keeping it honest** — add to CI so a hand-edited colour can't ship:

```yaml
- run: python3 tool/check_contrast.py lib/core/theme/app_theme.dart
```

## Why the contrast checker is not optional

A shared theme propagates defects exactly as efficiently as it propagates good
decisions. JekyllPress shipped `onError: Colors.white` on `#E57373` — **2.88:1,
a plain WCAG AA failure** — for six releases, and `outline == outlineVariant ==
surfaceContainerHighest` at 1.49:1, which made every card edge invisible. Both
were about to be copied into the next app.

The checker refuses to guess: if it cannot confidently identify a scheme it
fails rather than validating a merged light/dark mash-up that would pass and
mean nothing.

```
$ python3 tool/check_contrast.py lib/core/theme/app_theme.dart
  blue / dark
    ok  onSurface on surface          17.11:1  AAA  body text
    ok  onPrimary on primary           5.99:1  AA   label on a filled button
    ...
All pairs pass.
```

## Files

```
palette.py          the single source of truth for every colour
gen_theme.py        emits the Dart theme from palette.py — never hand-edit the output
check_contrast.py   verifies palette.py, or a real app's theme
letterforms.py      26 geometric lowercase letters on the shared grid
gen_brand.py        letter + accent + motif -> the four icon SVGs
raster_brand.sh     SVGs -> PNG masters for flutter_launcher_icons
gen_preview.py      regenerates the sheets in this README

template/           drop-in Flutter theme
preview/            the sheets above
```

Requires Python 3 (stdlib only) and `rsvg-convert` (`brew install librsvg`) for
rasterising.

## Changing something

Edit `palette.py`, then:

```bash
python3 tool/gen_theme.py && python3 tool/check_contrast.py && python3 tool/gen_preview.py
```

Existing apps are deliberately left alone. This is for what comes next.
